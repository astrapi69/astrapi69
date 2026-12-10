"""Lists where the public API of a library names a type of another library: every public or protected signature (the
output of javap -protected over the library's classes, so the members a subclass sees count too) that holds a class
of the other jar's packages. Reports, does not
fail: whether such a type makes a dependency's major a major of the library is the release's decision (RL-060).
usage: api_types_of.py <library jar> <dependency jar> <javap executable>"""
import subprocess
import sys
import zipfile

library_jar, dependency_jar, javap = sys.argv[1], sys.argv[2], sys.argv[3]


def classes_of(jar):
    with zipfile.ZipFile(jar) as archive:
        return [name[:-6].replace("/", ".") for name in archive.namelist()
                if name.endswith(".class") and name != "module-info.class"]


dependency_classes = set(classes_of(dependency_jar))
dependency_packages = sorted({name.rsplit(".", 1)[0] for name in dependency_classes if "." in name})
library_classes = [name for name in classes_of(library_jar) if "$" not in name or not name.split("$")[-1].isdigit()]
output = subprocess.run([javap, "-protected", "-cp", library_jar] + library_classes, check=True, capture_output=True,
                        text=True).stdout
hits = []
current = None
for line in output.splitlines():
    if line.startswith("Compiled from"):
        continue
    if line and not line.startswith(" ") and ("class " in line or "interface " in line or "enum " in line
                                               or "record " in line):
        current = line.strip().rstrip("{").strip()
    named = sorted({candidate for candidate in dependency_classes
                    if candidate.replace("$", ".") in line or candidate in line})
    if named:
        hits.append((current, line.strip(), named))
print(f"public API of {library_jar.rsplit('/', 1)[-1]} against {dependency_jar.rsplit('/', 1)[-1]}: "
      f"{len(library_classes)} classes read, {len(dependency_classes)} classes in {len(dependency_packages)} "
      f"packages of the dependency, {len(hits)} signatures name one")
for owner, signature, named in hits:
    print(f"  {owner} :: {signature}  [{', '.join(named)}]")
