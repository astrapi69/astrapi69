"""Lists the classes in jars or class directories that reference given classes or methods, read from the constant
pool of each class file, so that a consumer's runtime class path can be checked before a library's major release
takes a type away or changes a method (RL-127, the binary check of astrapi69/mystic-crypt-ui#985). A text search
of the bytes would also hit a name in a string constant and miss nothing a decoder sees differently; the constant
pool says exactly which class or method a class file links against.

A target without a method, such as io/github/astrapi69/lang/DefaultValue, matches a class constant naming it (an
array of it included), a field, method or interface method reference whose owner it is, and a descriptor or
signature that names it. A target with a method, io/github/astrapi69/lang/ClassExtensions.isInstantiable, matches a
method or interface method reference with that owner and that name, whatever its descriptor (a method reference
such as ClassExtensions::isInstantiable links through the same entry). Multi-release entries under META-INF/versions
are read like the others. Nested jars are not opened.

Prints one line per hit, "<jar or directory>!<class> -> <target> (<how>)", sorted, then a summary line with the number
of jars, class files and hits. Exit 0 when every input was read (with or without hits), 1 when a class file could not
be parsed, 2 for wrong arguments or an unreadable input: a scan that read nothing is not a pass.

Usage: jar-ref-scan.py --target <internal/Name>[.<method>] [--target ...] <jar or directory> [...]
       jar-ref-scan.py --target-file <file with one target per line> <jar or directory> [...]
       jar-ref-scan.py --self-test
"""
import os
import struct
import sys
import zipfile

# constant pool tags (JVMS 4.4) and the size of their payload in bytes; Utf8 has a length prefix instead
SIZES = {3: 4, 4: 4, 5: 8, 6: 8, 7: 2, 8: 2, 9: 4, 10: 4, 11: 4, 12: 4, 15: 3, 16: 2, 17: 4, 18: 4, 19: 2, 20: 2}


def constant_pool(data):
    """Parses the constant pool of one class file into {index: (tag, value)}."""
    if data[:4] != b"\xca\xfe\xba\xbe":
        raise ValueError("no class file (magic)")
    count = struct.unpack(">H", data[8:10])[0]
    pool = {}
    pos, i = 10, 1
    while i < count:
        tag = data[pos]
        pos += 1
        if tag == 1:
            length = struct.unpack(">H", data[pos:pos + 2])[0]
            pool[i] = (1, data[pos + 2:pos + 2 + length].decode("utf-8", "replace"))
            pos += 2 + length
        elif tag in SIZES:
            size = SIZES[tag]
            raw = data[pos:pos + size]
            if tag in (7, 8, 16, 19, 20):
                pool[i] = (tag, struct.unpack(">H", raw)[0])
            elif tag in (9, 10, 11, 12, 17, 18):
                pool[i] = (tag, struct.unpack(">HH", raw))
            else:
                pool[i] = (tag, None)
            pos += size
            if tag in (5, 6):
                i += 1  # a long or a double takes two entries
        else:
            raise ValueError("unknown constant pool tag %d at entry %d" % (tag, i))
        i += 1
    return pool


def references(data):
    """Yields (kind, owner, name) for what one class file links against: ("class", owner, None) and
    ("method", owner, name), owner as an internal name; ("descriptor", text, None) for every Utf8 entry, which
    the class targets search for "L<name>;"."""
    pool = constant_pool(data)

    def utf8(index):
        entry = pool.get(index)
        return entry[1] if entry and entry[0] == 1 else ""

    def class_name(index):
        entry = pool.get(index)
        return utf8(entry[1]) if entry and entry[0] == 7 else ""

    for tag, value in pool.values():
        if tag == 7:
            name = utf8(value)
            yield ("class", name.lstrip("[").removeprefix("L").removesuffix(";") if name.startswith("[") else name,
                   None)
        elif tag in (9, 10, 11):
            owner = class_name(value[0])
            nat = pool.get(value[1])
            member = utf8(nat[1][0]) if nat and nat[0] == 12 else ""
            yield ("class", owner, None)
            if tag in (10, 11):
                yield ("method", owner, member)
        elif tag == 1:
            yield ("descriptor", value, None)


def scan_bytes(data, targets):
    """Returns the sorted set of (target, how) one class file hits."""
    hits = set()
    for kind, owner, name in references(data):
        for target in targets:
            cls, _, method = target.partition(".")
            if method:
                if kind == "method" and owner == cls and name == method:
                    hits.add((target, "method reference"))
            elif kind == "class" and owner == cls:
                hits.add((target, "class or member reference"))
            elif kind == "descriptor" and ("L" + cls + ";") in owner:
                hits.add((target, "descriptor"))
    return hits


def class_files(path):
    """Yields (name, bytes) of every class file of a jar or a directory."""
    if os.path.isdir(path):
        for root, _, files in os.walk(path):
            for f in sorted(files):
                if f.endswith(".class"):
                    full = os.path.join(root, f)
                    with open(full, "rb") as stream:
                        yield os.path.relpath(full, path), stream.read()
    else:
        with zipfile.ZipFile(path) as jar:
            for entry in jar.namelist():
                if entry.endswith(".class"):
                    yield entry, jar.read(entry)


def scan(paths, targets):
    """Scans every path; returns (lines, jars, classes, errors)."""
    lines, classes, errors = [], 0, 0
    for path in paths:
        for name, data in class_files(path):
            classes += 1
            try:
                for target, how in sorted(scan_bytes(data, targets)):
                    lines.append("%s!%s -> %s (%s)" % (path, name, target, how))
            except (ValueError, IndexError, struct.error) as error:
                errors += 1
                lines.append("%s!%s: not parsed: %s" % (path, name, error))
    return sorted(lines), len(paths), classes, errors


def class_file(entries):
    """Builds a minimal class file whose constant pool holds the given entries, for the self-test."""
    body = b""
    count = 1
    for tag, value in entries:
        if tag == 1:
            raw = value.encode("utf-8")
            body += bytes([1]) + struct.pack(">H", len(raw)) + raw
        elif tag in (7, 8):
            body += bytes([tag]) + struct.pack(">H", value)
        elif tag in (10, 11, 12):
            body += bytes([tag]) + struct.pack(">HH", *value)
        elif tag == 5:
            body += bytes([5]) + struct.pack(">q", value)
            count += 1
        count += 1
    return b"\xca\xfe\xba\xbe" + struct.pack(">HHH", 0, 69, count) + body + b"\x00" * 8


def self_test():
    owner = "io/github/astrapi69/lang/ClassExtensions"
    # 1 Utf8 owner, 2 Class -> 1, 3 Utf8 name, 4 Utf8 descriptor, 5 NameAndType 3 4, 6 Methodref 2 5,
    # 7-8 a long (two entries), 9 Utf8 a descriptor naming DefaultValue, 10 Utf8 "[Lio/github/astrapi69/x/Y;",
    # 11 Class -> 10 (an array class constant)
    data = class_file([
        (1, owner), (7, 1), (1, "isInstantiable"), (1, "(Ljava/lang/Class;)Z"), (12, (3, 4)), (10, (2, 5)),
        (5, 42), (1, "(Lio/github/astrapi69/lang/DefaultValue;)V"), (1, "[Lio/github/astrapi69/x/Y;"), (7, 10),
    ])
    cases = [
        ([owner + ".isInstantiable"], {(owner + ".isInstantiable", "method reference")}),
        ([owner + ".getPath"], set()),
        ([owner], {(owner, "class or member reference")}),
        (["io/github/astrapi69/lang/DefaultValue"], {("io/github/astrapi69/lang/DefaultValue", "descriptor")}),
        (["io/github/astrapi69/x/Y"], {("io/github/astrapi69/x/Y", "class or member reference"),
                                       ("io/github/astrapi69/x/Y", "descriptor")}),
        (["io/github/astrapi69/lang/Default"], set()),
    ]
    failed = 0
    for targets, expected in cases:
        got = scan_bytes(data, targets)
        if got != expected:
            failed += 1
            print("FAIL %s: expected %s, got %s" % (targets, sorted(expected), sorted(got)))
    try:
        constant_pool(b"not a class file")
        failed += 1
        print("FAIL: a file without the magic was parsed")
    except ValueError:
        pass
    print("self-test: %d of %d cases failed" % (failed, len(cases) + 1))
    return 1 if failed else 0


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    targets, paths = [], []
    args = iter(argv)
    for arg in args:
        if arg == "--target":
            targets.append(next(args, ""))
        elif arg == "--target-file":
            with open(next(args, ""), encoding="utf-8") as stream:
                targets.extend(t.strip() for t in stream if t.strip() and not t.startswith("#"))
        else:
            paths.append(arg)
    if not targets or not paths or any(not t for t in targets):
        print(__doc__.strip().splitlines()[-3:][0], file=sys.stderr)
        return 2
    for path in paths:
        if not os.path.exists(path):
            print("no such jar or directory: %s" % path, file=sys.stderr)
            return 2
    lines, jars, classes, errors = scan(paths, targets)
    for line in lines:
        print(line)
    hits = sum(1 for line in lines if " -> " in line)
    print("scanned %d jars or directories, %d class files: %d hits, %d not parsed" % (jars, classes, hits, errors))
    if classes == 0:
        print("no class file read: not a pass", file=sys.stderr)
        return 2
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
