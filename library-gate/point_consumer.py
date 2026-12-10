"""Sets one version key of a consumer's gradle/libs.versions.toml, and fails unless the key is there exactly once.
usage: point_consumer.py <libs.versions.toml> <key, e.g. swing-base-components-version> <version>"""
import re
import sys

path, key, version = sys.argv[1], sys.argv[2], sys.argv[3]
with open(path, encoding="utf-8") as catalog:
    text = catalog.read()
new, count = re.subn(rf'^{re.escape(key)} = "[^"]*"$', f'{key} = "{version}"', text, flags=re.M)
if count != 1:
    sys.exit(f"{key} found {count} times in {path}, not once")
with open(path, "w", encoding="utf-8") as catalog:
    catalog.write(new)
print(f"{path}: {key} = \"{version}\"")
