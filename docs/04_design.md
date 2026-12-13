# Design: PRLand

PRLand is a terminal app made with Python and [Textual](https://textual.textualize.io).
It gets PR data by running the GitHub CLI (`gh`).

## Commands
The app shows the list of open PRs, and a command line under it.
The user types a command and presses `Enter`. The app answers in the line above
the command line.

| Command          | What it does                           | Example   |
|------------------|----------------------------------------|-----------|
| `list`           | Get the list of open PRs again, and leave the PR details | `list` |
| `view <number>`  | Show the details of a PR               | `view 23` |
| `view`           | Show the details of the chosen PR      | `view`    |
| `open <number>`  | Open a PR in the browser               | `open 24` |
| `open`           | Open the chosen PR in the browser      | `open`    |
| `merge <number>` | Merge a PR after checks pass and confirmation | `merge 25` |
| `merge`          | Merge the chosen PR after checks pass and confirmation | `merge` |
| `cleanup <number>` | Delete the local branch and worktree of a merged PR after confirmation | `cleanup 25` |
| `history`        | Show the merges and clean-ups of this repository | `history` |
| `exit`           | Close the app                          | `exit`    |

`cleanup` needs a number, because a merged PR is not in the list of open PRs.

The chosen PR is the PR shown in the details, or, when the list is shown,
the PR chosen in the list.

| Key     | What it does                                              |
|---------|-----------------------------------------------------------|
| `↑` `↓` | Choose a PR in the list, or scroll the PR details or the history |
| `Esc`   | Cancel the question asked, and go back to the list from the PR details or the history |

Example:
```
 #    Title                      Checks
 #24  Add list of PRs            pass
 #25  Open a PR in the browser   pending
 Opened PR 24 in the browser
 > open 24
```

The PR details take the place of the list:
```
 PR #23: docs: add sprint 1 use cases and diagram
 Author: musyaree
 Branch: docs/sprint-1-use-cases → main
 Review: Approved

 Name                          Result
 GitGuardian Security Checks   pass

 > view 23
```
A PR without checks shows `No checks`. If `view` fails, the screen stays as it
was and the line above the command line shows the message.

Before merging, the app asks the user to confirm in the answer line:
```
 Merge PR #25 (Sprint1 view pr details)? (yes/no)
 > yes
```
Only `yes` confirms; any other answer cancels. After typing `yes`, the app
checks that the PR has not changed, merges it on GitHub, saves the merge in the
history, and shows `Merged PR 25`.

If the PR has a local branch, the app then offers to clean up:
```
 Merged PR 25
 Delete branch sprint1-view-pr-details and worktree ../wt-view? (yes/no)
 > yes
```
`cleanup 25` asks the same question on one line. The part about the worktree is
left out when there is no worktree. Any answer other than `yes`, or pressing
`Esc`, shows `Clean up cancelled`.

If the PR has no local branch, the app shows only `Merged PR 25`. If it cannot
be cleaned up, the reason is shown under it. If the list is now empty or cannot
be shown, that reason is shown under `Merged PR 25` too.

Clean up deletes nothing until all checks pass:

| Case                                     | Message |
|------------------------------------------|---------|
| Branch and worktree deleted              | `Deleted branch sprint1-view-pr-details and worktree ../wt-view` |
| Branch deleted, there was no worktree    | `Deleted branch sprint1-view-pr-details` |
| No local branch                          | `Nothing to clean up for PR 25` |
| PR is not merged                         | `PR 25 is not merged. Nothing deleted` |
| Worktree has unsaved changes             | `Worktree ../wt-view has unsaved changes. Nothing deleted` |
| Branch has commits that are not in the PR | `Branch sprint1-view-pr-details has commits that are not in PR 25. Nothing deleted` |
| Branch is checked out in this folder or the main folder | `Branch sprint1-view-pr-details is checked out. Switch to another branch first. Nothing deleted` |
| Worktree is locked                       | `Worktree ../wt-view is locked. Nothing deleted` |
| Worktree of the branch was added or removed after the question | `PR 25 changed since it was checked. Run cleanup again. Nothing deleted` |
| git deleted the worktree but not the branch | `Deleted worktree ../wt-view, but not branch sprint1-view-pr-details: <git error>` |
| History cannot be saved                  | `Deleted branch sprint1-view-pr-details (could not save history: Cannot read the history file)` |

If git fails, the line shows git's message, such as
`This folder is not a Git repository` or `The git command is not installed`.

`history` shows the merges and clean-ups of the current repository in place of
the list, the newest first, in local time:
```
 Time               Action      PR    Title
 2026-12-13 14:05   Cleaned up  #25   Sprint1 view pr details
 2026-12-13 14:02   Merged      #25   Sprint1 view pr details

 > history
```
With no saved actions it shows `No merges or clean-ups yet`. If the history
file is damaged it shows `Cannot read the history file`, and the app keeps
running.

## Data Storage
PRLand gets the open PRs from `gh pr list --json` every time the list is shown.
The list shows at most 100 PRs, the newest first. `view` and `merge` always get
the PR again with `gh pr view --json`, so the details and checks are never old.
`merge` sends `headRefOid` to `gh pr merge --match-head-commit` so GitHub
refuses the merge if new commits were pushed since it was checked. One PR looks
like this:
```json
{"number": 23, "title": "docs: add sprint 1 use cases and diagram",
 "url": "https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand/pull/23",
 "author": {"login": "musyaree"},
 "headRefName": "docs/sprint-1-use-cases", "baseRefName": "main",
 "headRefOid": "8b5ddec537aae862e30c5dd10a6b95494c803fd4",
 "state": "OPEN", "isDraft": false,
 "reviewDecision": "APPROVED",
 "statusCheckRollup": [{"__typename": "CheckRun", "name": "GitGuardian Security Checks",
                        "status": "COMPLETED", "conclusion": "SUCCESS"}]}
```

PRLand saves merge and clean-up actions in `~/.prland/history.json` as a JSON array:
```json
[
  {
    "action": "merge",
    "repo": "2627-Gasal-KPPL/kpplb_group25_prLand",
    "pr_number": 25,
    "title": "Sprint1 view pr details",
    "branch": "sprint1-view-pr-details",
    "timestamp": "2026-12-08T14:00:00Z"
  }
]
```
A clean-up uses the same fields with `"action": "cleanup"`. `repo` is the
`owner/name` of the repository, because one file holds the actions of every
repository and `history` shows only the current one. `timestamp` is in UTC.
If the file cannot be read as this array, merge and clean up still finish and
say that the history was not saved, and the file is not overwritten. If the
name of the repository cannot be read, `repo` is empty, so `history` does not
show that action.

Clean up reads the PR with `gh pr view --json` and the local state with git:
`git for-each-ref` gets the last commit of the branch,
`git worktree list --porcelain -z` finds the worktree of the branch and whether
it is locked or its folder is gone, and `git status --porcelain` finds unsaved
changes. The branch is deleted only if its last commit is the `headRefOid` of
the merged PR, so commits that were never pushed are not lost.

After `yes`, all checks run again. Only then do `git worktree remove` and
`git branch -D` run, so a commit made while the question was shown is not lost.
Clean up always runs `git worktree prune` first, so git forgets any worktree
whose folder was deleted by hand. Files ignored by git, such as `.venv` or
`__pycache__`, are deleted with the worktree.

The PR details show the review status with these words:

| Word                | Value of `reviewDecision` |
|---------------------|---------------------------|
| `Approved`          | `APPROVED`                |
| `Changes requested` | `CHANGES_REQUESTED`       |
| `Review required`   | `REVIEW_REQUIRED`         |
| `No review needed`  | empty                     |

The Checks column shows one word for all checks of a PR:

| Word      | When                                                  |
|-----------|-------------------------------------------------------|
| `fail`    | At least one check failed, had an error, was cancelled, timed out, could not start, needs an action, or is stale |
| `pending` | No check failed, and at least one is not finished     |
| `pass`    | All checks passed, were skipped or are neutral        |
| `none`    | The PR has no checks                                  |

## Code Structure
```
src/
|-- main.py                 Starts the app
`-- prland/
    |-- gh.py               Runs gh and turns its errors into messages
    |-- checks.py           Turns the checks of a PR into one word
    |-- pull_requests.py    Gets PRs from GitHub
    |-- commands.py         Reads a typed command
    |-- browser.py          Opens a PR page in the browser
    |-- merge.py            Checks if a PR can be merged and merges it
    |-- history.py          Saves and reads merge and clean-up actions
    |-- git.py              Runs git
    |-- cleanup.py          Checks and deletes the local branch and worktree of a merged PR
    `-- ui/
        |-- app.py          The app
        |-- pr_list.py      The list of PRs and the command line
        |-- pr_details.py   The details of one PR
        `-- history_view.py The history of merges and clean-ups
```

| Function                          | File               | Job                                         | Req        |
|-----------------------------------|--------------------|---------------------------------------------|------------|
| `run_gh()`                        | `gh.py`            | Run `gh` and return its JSON output         | R1, R2, R3, R4 |
| `run_gh_text()`                   | `gh.py`            | Run `gh` and return its plain text output   | R4         |
| `user_message()`                  | `gh.py`            | Turn a `gh` error into a message from the use cases | R1, R2, R3, R4 |
| `check_result()`                  | `checks.py`        | Get the result of one check                 | R1, R2     |
| `overall_status()`                | `checks.py`        | Get one word for all checks of a PR         | R1         |
| `list_open()`                     | `pull_requests.py` | Get the open PRs                            | R1         |
| `get_pr()`                        | `pull_requests.py` | Get one PR by its number                    | R2, R4     |
| `review_label()`                  | `pull_requests.py` | Turn `reviewDecision` into a word           | R2         |
| `repo_name()`                     | `pull_requests.py` | Get the name of the repository              | R1, R4     |
| `get_url()`                       | `pull_requests.py` | Get the page URL of a PR                    | R3         |
| `parse_command()`                 | `commands.py`      | Split a typed command into its name and PR number | R1, R2, R3, R4 |
| `open_page()`                     | `browser.py`       | Open a PR page and return the answer        | R3         |
| `check_mergeable()`               | `merge.py`         | Check that a PR is open, not a draft, and all checks pass | R4 |
| `merge_pr()`                      | `merge.py`         | Re-check, merge on GitHub, and record in history | R4    |
| `record_action()`                 | `history.py`       | Append a merge or clean-up action to history | R4, R5, R6 |
| `save_action()`                   | `history.py`       | Record an action, and return the note to add to its message if saving failed | R4, R5 |
| `read_actions()`                  | `history.py`       | Get the actions of one repository, newest first, ready to show | R6 |
| `run_git()`                       | `git.py`           | Run `git` and return its plain text output  | R5         |
| `plan_cleanup()`                  | `cleanup.py`       | Find the branch and worktree of a PR and check that they can be deleted | R5 |
| `run_cleanup()`                   | `cleanup.py`       | Check again, delete the worktree and branch, and record in history | R5 |
| `PRListScreen.on_input_submitted()` | `ui/pr_list.py`  | Run the typed command or answer the question asked | R1, R2, R3, R4, R5 |
| `PRListScreen.answer()`           | `ui/pr_list.py`    | Show a message, and drop any question asked | R1, R2, R3, R4, R5, R6 |
| `PRListScreen.ask()`              | `ui/pr_list.py`    | Ask a question ending in `(yes/no)` and remember what to do on `yes` | R4, R5 |
| `PRListScreen.action_go_back()`   | `ui/pr_list.py`    | Cancel the question asked, and go back to the list | R2, R4, R5, R6 |
| `PRListScreen.show()`             | `ui/pr_list.py`    | Show the list, the PR details or the history, and hide the others | R1, R2, R6 |
| `PRListScreen.show_list()`        | `ui/pr_list.py`    | Show the list, or why it is empty           | R1         |
| `PRListScreen.load_list()`        | `ui/pr_list.py`    | Get and show the list, and return why it is empty | R1, R4 |
| `PRListScreen.view_pr()`          | `ui/pr_list.py`    | Get the typed or chosen PR and show its details | R2     |
| `PRListScreen.open_pr()`          | `ui/pr_list.py`    | Open the typed or chosen PR                 | R3         |
| `PRListScreen.merge_pr()`         | `ui/pr_list.py`    | Check a PR and ask for merge confirmation   | R4         |
| `PRListScreen.confirm_merge()`    | `ui/pr_list.py`    | Merge the confirmed PR, refresh the list, and offer clean up | R4, R5 |
| `PRListScreen.cleanup_pr()`       | `ui/pr_list.py`    | Check a PR and ask for clean-up confirmation | R5        |
| `PRListScreen.ask_cleanup()`      | `ui/pr_list.py`    | Ask to clean up a PR, under the merge message if there is one | R5 |
| `PRListScreen.confirm_cleanup()`  | `ui/pr_list.py`    | Clean up the confirmed PR                   | R5         |
| `PRListScreen.show_history()`     | `ui/pr_list.py`    | Show the history of this repository         | R6         |
| `PRDetails.show_pr()`             | `ui/pr_details.py` | Show the details of one PR                  | R2         |
| `HistoryView.show_rows()`         | `ui/history_view.py` | Show each action with its time, type, PR number, and title | R6 |

- `list_open()` gets all open PRs. `get_pr()` gets one PR by its number, also a
  PR that is merged or closed. Both return the same `PullRequest`, with `number`,
  `title`, `url`, `author`, `head`, `base`, `review` and `checks` (a list of
  `Check` with `name` and `result`). Its `status` property gives the word for the
  Checks column.
- Each command runs a method named `command_<name>()` in `PRListScreen`, for
  example `command_view()`. A new command only needs a line in `USAGE` and this
  method. The app stops at start if a command in `USAGE` has no method.
- `plan_cleanup()` returns a `Cleanup` with `pr`, `branch`, `tip` (its last
  commit), `folder` (the full path of the worktree, for git) and `worktree` (the
  same folder as shown to the user), or raises an error whose message says why
  nothing is deleted. `NothingToCleanUp` is that error when there is no local
  branch, so after a merge the app shows only the merge message. `run_cleanup()` only runs after the
  user confirms, so nothing is deleted before all checks pass.
- `save_action()` is used by both merge and clean up, so both finish and add
  `(could not save history: ...)` when the history cannot be saved.
- `confirm_merge()` waits for `load_list()` before it asks about clean up, so
  refreshing the list cannot overwrite the question. `answer()` drops any
  question asked, so a question only waits for an answer while it is shown.
- `GitError` is a kind of `GhError`, so the screen shows git and gh errors the
  same way.
- `record_action()` and `read_actions()` read the file the same way. A damaged
  file raises `Cannot read the history file` instead of stopping the app.
- One `ask()` handles every yes question (merge, clean up, and clean up after
  merge), so a new question does not need new code in `on_input_submitted()`.
