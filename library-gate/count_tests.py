"""Counts the JUnit XML results of a test task and fails when there are none or when any failed (RL-076, gate
principle 3: a gate reports what it measured, and "no results" never reads as green).
usage: count_tests.py <label> <results directory>"""
import glob
import sys
import xml.etree.ElementTree as ElementTree

label, directory = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(directory + "/**/*.xml", recursive=True))
totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
for path in files:
    suite = ElementTree.parse(path).getroot()
    for key in totals:
        totals[key] += int(suite.get(key, 0))
print(f"{label}: {len(files)} classes, {totals['tests']} tests, {totals['failures']} failures, "
      f"{totals['errors']} errors, {totals['skipped']} skipped")
if not files or totals["tests"] == 0:
    sys.exit(f"{label}: no test results in {directory}, the gate refuses to read that as green")
if totals["failures"] or totals["errors"]:
    sys.exit(f"{label}: failures or errors")
