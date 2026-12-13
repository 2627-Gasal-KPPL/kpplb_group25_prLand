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
| `exit`           | Close the app                          | `exit`    |
<!-- Faeyzar: add clean up (UC5) and history (UC6) commands here -->

The chosen PR is the PR shown in the details, or, when the list is shown,
the PR chosen in the list.

| Key     | What it does                                              |
|---------|-----------------------------------------------------------|
| `↑` `↓` | Choose a PR in the list, or scroll the PR details         |
| `Esc`   | Go back to the list from the PR details                   |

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
 Merge PR #25 (Sprint1 view pr details)? Type yes to confirm, or anything else to cancel
 > yes
```
After typing `yes`, the app checks that the PR has not changed, merges it on
GitHub, saves the merge in the history, and shows `Merged PR 25`.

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
    "repo": "kpplb_group25_prLand",
    "pr_number": 25,
    "title": "Sprint1 view pr details",
    "branch": "sprint1-view-pr-details",
    "timestamp": "2026-12-08T14:00:00Z"
  }
]
```
<!-- Faeyzar: adjust the history file format for R5/R6 if needed -->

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
    |-- history.py          Saves merge and clean-up actions
    `-- ui/
        |-- app.py          The app
        |-- pr_list.py      The list of PRs and the command line
        `-- pr_details.py   The details of one PR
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
| `record_action()`                 | `history.py`       | Append a merge or clean-up action to history | R4        |
| `PRListScreen.on_input_submitted()` | `ui/pr_list.py`  | Run the typed command or merge confirmation | R1, R2, R3, R4 |
| `PRListScreen.show_list()`        | `ui/pr_list.py`    | Show the list, or why it is empty           | R1         |
| `PRListScreen.view_pr()`          | `ui/pr_list.py`    | Get the typed or chosen PR and show its details | R2     |
| `PRListScreen.open_pr()`          | `ui/pr_list.py`    | Open the typed or chosen PR                 | R3         |
| `PRListScreen.merge_pr()`         | `ui/pr_list.py`    | Check a PR and ask for merge confirmation   | R4         |
| `PRListScreen.confirm_merge()`    | `ui/pr_list.py`    | Merge the confirmed PR and refresh the list | R4         |
| `PRDetails.show_pr()`             | `ui/pr_details.py` | Show the details of one PR                  | R2         |

- `list_open()` gets all open PRs. `get_pr()` gets one PR by its number, also a
  PR that is merged or closed. Both return the same `PullRequest`, with `number`,
  `title`, `url`, `author`, `head`, `base`, `review` and `checks` (a list of
  `Check` with `name` and `result`). Its `status` property gives the word for the
  Checks column.
- Each command runs a method named `command_<name>()` in `PRListScreen`, for
  example `command_view()`. A new command only needs a line in `USAGE` and this
  method. The app stops at start if a command in `USAGE` has no method.
