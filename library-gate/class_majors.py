"""Reads the class file major version of every class in a jar and fails unless all are the expected one (RL-078:
the library chain runs on JDK 25, class file major 69).
usage: class_majors.py <jar> <expected major, e.g. 69>"""
import collections
import struct
import sys
import zipfile

jar, expected = sys.argv[1], int(sys.argv[2])
majors = collections.Counter()
with zipfile.ZipFile(jar) as archive:
    for name in archive.namelist():
        if not name.endswith(".class"):
            continue
        header = archive.read(name)[:8]
        if header[:4] != b"\xca\xfe\xba\xbe":
            sys.exit(f"{name} in {jar} is no class file")
        majors[struct.unpack(">H", header[6:8])[0]] += 1
print(f"class majors of {jar}: " + ", ".join(f"{major}: {count}" for major, count in sorted(majors.items())))
if not majors:
    sys.exit(f"{jar} holds no class, the gate refuses to read that as green")
if set(majors) != {expected}:
    sys.exit(f"{jar}: expected only major {expected}")
