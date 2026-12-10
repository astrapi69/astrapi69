<!-- Generated from the consolidated rule inventory of 2026-11-06; the rule ids are explained in provenance.md. Change a rule here by pull request. -->

# The Java family

Read on demand; the rules every session needs are in core/.

- Apply the workflow rules of mystic-crypt's workflow.md in all three crypt-family repositories (mystic-crypt, crypt-data, crypt-api), whichever the work starts in. (AG-112)
- Deprecate a replaced method instead of removing it, and remove it only in the next major. (AG-113)
- Move master onto the tag at every Java family release: a fast-forward where master is an ancestor, else a merge of the tag, never a force push, leaving no diff to the tag; other projects keep their own release path. (RL-091)
- Use a family library that almost fits: check first that its package is exported to JPMS modules and that it behaves correctly, and fix a defect at its source or report the gap in its repository instead of working around it quietly; a workaround is conscious, with a comment naming the issue and why, and an open vulnerability goes only to a private advisory. (RL-101)
- Keep as a project's own only what it defines itself and what must not move with a library: identifiers in a persisted or signed format, its domain rules and its user-facing text. (RL-103)
- Declare a dependency where it is used, declare a used dependency directly instead of inheriting it through another, and import nothing just in case. (RL-104)
- Inside a family library, walk the hierarchy top-down and stop at the first level that fits: never an own cryptographic primitive, the JDK first (checked before assuming Bouncy Castle), own code last. (RL-105)
- Add a new dependency to a library only after asking and only when the JDK, Bouncy Castle and the family do not fit: maintained, no known CVEs, a sane transitive footprint, JPMS-capable. (RL-106)
- Compile, test and release every family library on JDK 25; one on an older version moves to 25 at its next release as a new major, with one CHANGELOG sentence naming the new minimum. (RL-108)
- Build only through the Gradle wrapper (./gradlew), with dependency versions in the version catalog gradle/libs.versions.toml. (RL-109)
- Give every new public package of a JPMS module its exports entry in module-info.java, and check that the consumer really resolves it. (RL-110)
- Keep a family library's everyday gate at ./gradlew build, run by its CI workflow in GitHub Actions (AG-021), with the tests, the JaCoCo floor inside check, and Spotless; format every file and its license header through spotlessApply before committing, never by hand against the formatter. (RL-112)
- Make javadoc warnings break the build (failOnError, -Werror, check depending on javadoc) at the next regular release of each repository an agent touches anyway, proven by a deliberately missing doc that fails it in a GitHub Actions run started by workflow_dispatch on a branch pushed for it alone and deleted after the run, as the red run of RL-001 (AG-074), with the run linked in the PR; a release that only fixes a bug goes out without it, and it comes with the next regular release. (RL-113)
- Until a repository has -Werror, check javadoc for warnings in a GitHub Actions run started by workflow_dispatch (AG-021), with LC_ALL=C and a forced rerun, grepping the full log for warning|warnung and the summary line; never conclude from a default-locale or -q run. (RL-114)
- Fix the javadoc locale to en_US (options.locale plus the user.language and user.country jFlags) together with -Werror, proven by a GitHub Actions build under a German locale (AG-021) that gives lang=en, English texts and equal artifacts. (RL-115)
- Build every family library reproducibly: Build-Jdk-Spec as the only JDK entry in the manifest, javac --release, reproducible archives, mavenLocal() only with -PuseMavenLocal, the JDK pinned in .sdkmanrc and workflows; a repository that still reads mavenLocal() ungated gets the gate at its next release, as -Werror by RL-113. (RL-116)
- Let the build of every family library compare its jar with its last published release by japicmp, as part of ./gradlew build, through the family pattern gradle/api-compatibility.gradle of crypt-data: a minor or patch release fails on any binary or source incompatible change, unless a documented entry in the repository's japicmp configuration (the element, the reason and the issue) accepts it; a major only reports them; a repository without the check gets it at its next release, as -Werror by RL-113. (RL-128)
- Build a release with the JDK the repository pins, and take a newer JDK patch release deliberately in a small PR of its own that passes the gate, never automatically. (RL-117)
- Raise a family repository to the current Gradle together with the dependency currency check of RL-120, though never before a security release and never in a hotfix (RL-065, RL-093), through its make targets (gradle-update first, then version-catalog-update), each in a pull request of its own (AG-075), so that under the squash pilot (NW-026) the wrapper's own commit is its pull request; in a repository without a Makefile the Gradle tasks are run directly, and it gets a Makefile only when it is touched anyway. An agent runs the targets in GitHub Actions (AG-021); the maintainer may run them locally. The wrapper stands in its own commit: generated twice, its jar checked against the published sha256, .gitattributes; when the new Gradle needs a raised plugin for the build to be green, that bump goes into the same commit (RL-002). Fix every warning of Gradle itself that a GitHub Actions run with --warning-mode all prints (AG-021), not those of javac or Javadoc: a warning from a foreign plugin, one from outside the family, by raising the plugin, and one from a family plugin at its source (RL-101); name what is left in the pull request text with its source, together with a draft of the report to the foreign project (AG-106). (RL-118)
- Run the dependency currency check at the start of every cycle, right after the release that opened it, and again before the release PR: the version catalog through the make target version-catalog-update, in a repository without a Makefile through the Gradle task directly (RL-118), which is versionCatalogUpdate with the stable selector of gradle/version-catalog-update.gradle, the pattern of crypt-data (test-object#17) that a repository gets together with the target, while dependencyUpdates only reports and raises nothing; lift the newest releases, with test counts before and after; fix a test that no longer compiles, never disable it, and build no gate or tool for this. GitHub Actions are dependencies too: pin every uses: to the full commit SHA of the newest release, with the version as a comment; this check covers them, whoever touches a workflow checks its actions, and an agent reports an outdated version as soon as it sees one, unasked. What the make target does not raise, the GitHub Actions pins among it, is checked through a self-hosted Renovate, without a cooldown; "build no gate or tool" still holds for tools of our own. A version the maintainer has excluded for licence reasons, named with its reason and date, is the one exception to "the newest release", and no agent reports it as outdated: gradle/actions from v6, whose caching component comes under separate terms of use (F2, 2026-11-20). (RL-120)
- Judge a transitive bump by the end-to-end suite, not by compilation: Gradle resolves a version conflict to the higher version whatever the consumer pins. Where that suite does not run on pull requests, start it on the bump's branch by workflow_dispatch and merge only once it is green (AG-093). (RL-121)
- Use release tags of the shape RELEASE-<projectVersion>, never vX.Y, made with the tagging target (./gradlew tagRelease, make tag-release) and never retyped from prose. (RL-122)
- Force only the test tasks in the release gate, each by name with its own --rerun, never --rerun-tasks; the release gate is a workflow started by workflow_dispatch, and the everyday CI builds without --rerun. (RL-123)
- Have the workflow upload a failed suite's test results as an artifact of its run (if: failure() or always()), so a rerun does not lose them, and give release gate runs TMPDIR and -Djava.io.tmpdir on a disk of the runner with room. (RL-124)
- In a repository where PIT runs only on GitHub, merge a PR whose head has a pitest run (in the required check, in a path-filtered mutation workflow or started by workflow_dispatch) only when that run is green, also while its check is not required; where PIT runs only after the merge (AG-093), a red PIT run on the main development branch is fixed before anything else, or the pull request that caused it is reverted (AG-077). (RL-125)
- Write Java tests with JUnit Jupiter, with AssertJ-style fluent assertions where the neighbouring tests already use them. (RL-126)
- Give every class, test classes included, and every public member Javadoc in the style of its neighbours, and keep an existing {@inheritDoc} as it is. (DC-026)
- End a Javadoc sentence without a dot unless another sentence follows it. (DC-027)

## Where to look

Before writing a class, a helper, a constant or an enum, look for it in the family first (RL-099). Where the
capabilities are:

| What | Where |
|---|---|
| algorithm names, key formats, key sizes, hash and cipher enums | crypt-api: `KeyPairGeneratorAlgorithm` (Ed25519, ML-DSA, SLH-DSA), `HashAlgorithm`, `KeyFormat`, `KeyFileFormat` |
| key readers and writers, PEM/DER, hex, certificates | crypt-data: `PrivateKeyReader`, `PublicKeyExtensions`, `HexExtensions` |
| signing, verifying, encryption, KEM, Shamir sharing, password hashing | mystic-crypt: `Ed25519Signer`, `Ed25519Verifier`, `SecretSharing`, the picocli command line |
| checksums | checksum-up |
| trees | gen-tree, tree-api |
| Swing components bound to a model | swing-model-components, swing-base-components, swing-renderer, swing-table-components, swing-tree-component, menu-action |
| random test data, test doubles | randomizer, test-object |
| files and IO | file-worker, silly-io, silly-collection |

The family's catalog of capabilities, entry points and tools is kept in the maintainer's private notes.
