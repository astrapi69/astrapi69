"""Writes the checksums of the candidate the consumer job published into every dependency verification file of the
consumer, the way the pull request that later takes the release does, so the consumer verifies the candidate instead
of being run leniently. The candidate's files are those under the local Maven repository in a version directory of
the expected version that are newer than the stamp written before the publishing step. A component of the same
coordinates that a file already holds is replaced.
usage: trust_candidate.py <consumer directory> <local Maven repository> <version> <stamp file>"""
import hashlib
import os
import re
import sys

KINDS = (".jar", ".pom", ".module")

consumer, repository, version, stamp = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
published_after = os.path.getmtime(stamp)

components = {}
for directory, _, files in os.walk(repository):
    if os.path.basename(directory) != version:
        continue
    for name in sorted(files):
        path = os.path.join(directory, name)
        if not name.endswith(KINDS) or os.path.getmtime(path) <= published_after:
            continue
        parts = os.path.relpath(directory, repository).split(os.sep)
        group, artifact = ".".join(parts[:-2]), parts[-2]
        with open(path, "rb") as candidate:
            digest = hashlib.sha256(candidate.read()).hexdigest()
        components.setdefault((group, artifact), []).append((name, digest))
if not components:
    sys.exit(f"no file of version {version} published after the stamp under {repository}: nothing to trust")


def component_xml(group, artifact, artifacts):
    lines = [f'      <component group="{group}" name="{artifact}" version="{version}">']
    for name, digest in artifacts:
        lines.append(f'         <artifact name="{name}">')
        lines.append(f'            <sha256 value="{digest}" origin="library gate candidate"/>')
        lines.append("         </artifact>")
    lines.append("      </component>")
    return "\n".join(lines) + "\n"


files = []
for directory, subdirectories, names in os.walk(consumer):
    subdirectories[:] = [name for name in subdirectories if name not in (".git", "build", ".gradle")]
    if os.path.basename(directory) == "gradle" and "verification-metadata.xml" in names:
        files.append(os.path.join(directory, "verification-metadata.xml"))
if not files:
    print(f"{consumer} has no dependency verification file: nothing to write")
    sys.exit(0)

for path in sorted(files):
    with open(path, encoding="utf-8") as metadata:
        text = metadata.read()
    if len(re.findall(r"^ *</components>$", text, re.M)) != 1:
        sys.exit(f"{path} has no single <components> block to write into")
    for (group, artifact), artifacts in sorted(components.items()):
        existing = re.compile(
            rf'^ *<component group="{re.escape(group)}" name="{re.escape(artifact)}" version="{re.escape(version)}">'
            r"\n.*?</component>\n", re.M | re.S)
        text = existing.sub("", text)
        text = re.sub(r"^( *)</components>$", lambda end: component_xml(group, artifact, artifacts) + end.group(0),
                      text, count=1, flags=re.M)
    with open(path, "w", encoding="utf-8") as metadata:
        metadata.write(text)
    print(f"{path}: trusts {sum(len(a) for a in components.values())} files of {len(components)} components")
for (group, artifact), artifacts in sorted(components.items()):
    for name, digest in artifacts:
        print(f"{group}:{artifact}:{version} {name} sha256 {digest}")
