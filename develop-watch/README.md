# The develop watch

The required checks guard a pull request, not what develop becomes after the merge or in the night: a heavy suite
that runs only on develop (AG-093) can turn red there without anybody being told. In mystic-crypt-ui the UI tests
stayed red on develop for two hours after astrapi69/mystic-crypt-ui#1333, through two further merges. The develop
watch reports such a run in an issue of the repository, so that it is seen before the next merge lands on it, and
closes the issue when the workflow passes again (AG-077, AG-093: a red run on develop is fixed before anything else,
or the pull request that caused it is reverted).

It is a composite action, `action.yml` of this directory, which runs `develop_watch.py` with the calling job's token.
A repository calls it from a workflow of its own, because only a workflow in that repository can start on
`workflow_run` of its workflows. The script travels with the action: the commit the caller pins is the script that
runs.

## What it does

When a watched workflow finishes a run on develop, the newest completed push or scheduled run of that workflow there
decides:

- red (failure, timed_out, startup_failure): the issue `develop is red: <workflow>` with the label `develop-red` is
  opened, the label created first where the repository lacks it, or the run is added to the open issue. The issue
  names the run, the commit and the jobs that did not pass, nothing from a log.
- green (success): the open issue gets a comment and is closed, unless a newer run of the workflow on develop has not
  completed yet (queued, waiting or in a second attempt); that run decides once it has
  (astrapi69/mystic-crypt-ui#1387).
- anything else (cancelled, skipped, ...): nothing; the run that replaced it reports for itself.

A run dispatched by hand, one of a pull request and one from a fork are never read. Started by hand with a run id, the
watch reports that run itself, and what it writes says it was replayed. A watch that cannot ask GitHub or cannot write
ends red, never green. `develop_watch.py` has the details in its docstring.

## Calling it

`.github/workflows/develop-watch.yml` in the repository, with its own list of the workflows to watch, each by its
`name:`:

```yaml
name: Develop watch

on:
  workflow_run:
    workflows:
      - Java CI with Gradle
      - CodeQL
    types: [ completed ]
    branches: [ develop ]
  workflow_dispatch:
    inputs:
      run-id:
        description: 'A completed push or scheduled run on develop of this repository, reported as it is (replayed)'
        required: true

permissions: {}

concurrency:
  # one report per workflow at a time; a newer pending one replaces an older pending one, which loses nothing,
  # because every report reads the newest run of the workflow on develop
  group: develop-watch-${{ github.event.workflow_run.workflow_id || github.run_id }}
  cancel-in-progress: false

jobs:
  report:
    if: >-
      github.event_name == 'workflow_dispatch' ||
      (github.event.workflow_run.head_repository.full_name == github.repository &&
       (github.event.workflow_run.event == 'push' || github.event.workflow_run.event == 'schedule'))
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      actions: read
      issues: write
    steps:
      - name: Report the state of the workflow on develop
        uses: astrapi69/astrapi69/develop-watch@<the full SHA of a commit on main>
        with:
          run-id: ${{ github.event.workflow_run.id || inputs.run-id }}
          replay: ${{ github.event_name == 'workflow_dispatch' }}
```

Watch every workflow that runs on develop by push or on a schedule and checks something. Leave out what runs only on
pull requests (Closing references, Release freeze), on a tag or by hand (publishing, the release gate), and what only
reports (Dependency submission, a test badge): the watch reads push and scheduled runs only, and a workflow that
checks nothing has nothing to report. A workflow that is added or renamed joins the list in the same change; a name
missing from the list is not watched, and nothing says so.

`workflow_run` starts the workflow file of the default branch, so the watch begins with the first run that completes
after the caller is merged there, and `gh workflow run develop-watch.yml -f run-id=<id>` works only from then on.
Replaying a green run where no issue is open writes nothing and shows that the action, the token and the script work.

The pinned SHA is raised by hand, in a pull request of the calling repository, when the watch changes here.

## Tests

`python3 develop-watch/develop_watch_test.py` drives the script as a program against a fake `gh` and never asks
GitHub. `.github/workflows/develop-watch-tests.yml` runs it on every change to this directory.
