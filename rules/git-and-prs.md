<!-- Generated from the consolidated rule inventory of 2026-11-06; the rule ids are explained in provenance.md. Change a rule here by pull request. -->

# Git, pull requests and issues

Read on demand; the rules every session needs are in core/.

- Pass every commit through the repository's hooks; when a hook rewrote files, re-stage them, check `git diff --cached` and commit again. (AG-086)
- Before a local merge, confirm you are on the target branch: a checkout fails when another worktree holds that branch, and the merge then reports 'Already up to date'. (AG-087)
- In a PR for one sub-issue write `Closes #<sub-issue>` first and `Refs #<umbrella>` after it; only a PR closes the umbrella, the one of its last part, with `Closes #<umbrella>`; a rest that is deferred first becomes a new issue under NW-016, which that PR names; never close an umbrella by hand (AG-069). (AG-088)
- When the repository has a PR template, mirror its section headings in the PR body. (AG-089)
- Self-merge only after GitGuardian reported success on the PR's current head; if its run stays queued, push one empty commit to trigger it and wait for that success. (AG-090)
- Under strict branch protection, merge develop into the PR branch first and wait for a fresh green round before you merge. (AG-091)
- Let the tooling wait for the checks: `gh pr merge <n> --auto --merge` in the libraries, the project's own merge target where it has one (mystic-crypt-ui: `make merge-pr PR=<n>`). (AG-092)
- A pull request runs the required check and the security scans: the build, the unit tests, the formatting, CodeQL and the secret scan. A heavy suite (UI and end-to-end tests, smoke tests, mutation tests, a platform matrix) runs on the main development branch after the merge, every night or in the release gate, as the repository sets it, and a release's smoke test in that gate; on a pull request it runs only where a path filter limits it to the changes that touch what it measures, or into a hotfix branch. On any other branch it is started by workflow_dispatch when the change needs it, and for a test in such a suite those runs are the red and green runs of RL-001 and RL-002. A red run of a heavy suite on the main development branch is fixed before anything else, or the pull request that caused it is reverted (AG-077). So read a green PR as 'the PR checks are green', not 'develop is green': checks that run only after the merge or nightly still have to pass. (AG-093)
- For a breaking dependency upgrade, bump the version first behind backward-compatible re-exports and migrate the call sites after, so every commit stays green. (AG-094)
- Give an item that waits for a named condition the label `blocked` and the condition in writing, not a P stage; blocked is not P0 even when critical. (AG-095)
- When an issue needs a label the repository lacks, copy it in name, colour and description from a family repository that has it, read it back, then apply it; never improvise or overwrite one. (AG-096)
- Classify a finding's environment (development or production setup) before you assign its urgency. (AG-097)
