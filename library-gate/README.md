# The library release gate

Two workflows of this repository check a release of a family library. Both are started by hand
(`workflow_dispatch`), read only public repositories and public artifacts, and use no secret. They live here because
standard runners are free of charge in a public repository, and because one copy then serves every library.

## library release gate (`.github/workflows/library-gate.yml`)

Gates one commit of one library before it is tagged: the tests forced, the build with the API comparison where the
library has one, javadoc, the class file major of every class, no pre-release version in the dependency tree, and a
build against an empty local Maven repository. With a consumer named, a second job publishes the library to the
runner's local Maven repository under the expected version and builds that consumer against it. The consumer's
dependency verification files are given the candidate's checksums first, as the pull request that later takes the
release gives them, so the consumer runs verified and needs no `--dependency-verification lenient`; and a build a
consumer test starts itself finds a candidate that is a Gradle plugin too.

```bash
gh workflow run library-gate.yml -R astrapi69/astrapi69 \
  -f repository=crypt-data -f ref=<full SHA> -f expected_version=13.4 \
  -f consumer_repository=mystic-crypt -f consumer_ref=<full SHA> -f consumer_version_key=crypt-data-version
```

A library of lightblueseas is gated with `-f owner=lightblueseas`, and a consumer of lightblueseas is named with
`-f consumer_owner=lightblueseas`; without them the owner is astrapi69.

The run summary names the gated commit, its tree and its version, and one line per check with what it measured. A
check that found nothing to measure fails; it never reads as green.

The gate job sets up a SoftHSM2 token on its runner, with the label, the test PINs and the system property
`PKCS11_TEST_CONFIG` of crypt-data's own CI, so the PKCS#11 tests of a library run in the gate instead of skipping
themselves; a library without such tests ignores it. The line of the test count names how many tests were skipped:
compare that number with the library's own CI run of the same tree.

The scripts the workflow calls are the files of this directory:

| File | What it checks |
|---|---|
| `count_tests.py` | counts the JUnit results of a test task; no results or a failure fails |
| `class_majors.py` | the class file major of every class in the jar |
| `no_prerelease.py` | no SNAPSHOT anywhere, no pre-release version on the runtime classpath |
| `api_types_of.py` | lists where the public API names a type of another library |
| `point_consumer.py` | sets the library's version key in the consumer's version catalog |
| `maven-local.gradle` | init script: the consumer resolves the library from the local Maven repository |
| `trust_candidate.py` | writes the checksums of the published candidate into every dependency verification file of the consumer |
| `candidate-plugins.init.gradle` | init script for the Gradle home's init.d: every build on the runner, one a consumer test starts included, finds a candidate Gradle plugin |
| `jar-ref-scan.py` | lists the classes that still reference what the library took away |

## central release check (`.github/workflows/central-release-check.yml`)

Reads a published release from repo1.maven.org the way a consumer does: the same file set as the release before,
the `.md5` and `.sha1` of every file, and every signature made by the expected signing key of the expected primary
key. Checksum files that only the upload path decides (`.asc.md5`, `.asc.sha1`, `.sha256`, `.sha512`) are left out
of the comparison, so a first release through the Central Portal compares with the last one before it.

```bash
gh workflow run central-release-check.yml -R astrapi69/astrapi69 \
  -f artifact=crypt-data -f version=13.4 -f previous_version=13.3.2
```
