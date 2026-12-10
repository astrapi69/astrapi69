"""Checks Gradle dependency and build environment reports for versions a release must not have (RL-074, RL-075):
a SNAPSHOT anywhere (every configuration, test scope and build script) fails, and a milestone, RC, alpha, beta or
preview version fails on the runtime classpath. Only the version a line resolves to counts ("4.5.0-M2 -> 4.6.0"
resolves to 4.6.0). A pre-release version elsewhere (a tool configuration) is listed, not failed. Prints the number
of lines searched, so "none found" and "nothing searched" never read the same.
usage: no_prerelease.py <report file>..."""
import re
import sys

COORDINATE = re.compile(r"[+\\]--- (\S+?):(\S+?)(?::(\S+?))?(?: -> (\S+))?(?: \([a-z*]\))*\s*$")
SNAPSHOT = re.compile(r"-SNAPSHOT$", re.IGNORECASE)
PRERELEASE = re.compile(r"([-.](RC|CR)[0-9]*|-M[0-9]+|[-.](alpha|beta|preview)[0-9.]*)$", re.IGNORECASE)
RUNTIME = {"runtimeClasspath", "runtimeElements", "apiElements"}

searched = 0
failed = []
listed = []
for path in sys.argv[1:]:
    configuration = None
    with open(path, encoding="utf-8", errors="replace") as report:
        for number, line in enumerate(report, 1):
            searched += 1
            header = re.match(r"^([A-Za-z][A-Za-z0-9]*)( - |$)", line)
            if header and "---" not in line:
                configuration = header.group(1)
                continue
            match = COORDINATE.search(line)
            if not match:
                continue
            resolved = match.group(4) or match.group(3) or ""
            where = f"{path}:{number} [{configuration}] {match.group(1)}:{match.group(2)}:{resolved}"
            if SNAPSHOT.search(resolved):
                failed.append(where + " (SNAPSHOT)")
            elif PRERELEASE.search(resolved):
                (failed if configuration in RUNTIME else listed).append(where)
print(f"pre-release versions: {len(failed)} refused, {len(listed)} listed outside the runtime classpath, "
      f"in {searched} lines of {len(sys.argv) - 1} reports")
for line in failed:
    print("REFUSED " + line)
for line in listed:
    print("listed  " + line)
if searched == 0:
    sys.exit("no report lines, the gate refuses to read that as green")
if failed:
    sys.exit("a SNAPSHOT in the dependency tree, or a pre-release version on the runtime classpath")
