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
| `exit`           | Close the app                          | `exit`    |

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

## Data Storage
PRLand saves nothing. It gets the open PRs from `gh pr list --json` every time
the list is shown. The list shows at most 100 PRs, the newest first. `view`
always gets the PR again with `gh pr view --json`, so the details are never old. Both ask for the same fields. One PR looks like this:
```json
{"number": 23, "title": "docs: add sprint 1 use cases and diagram",
 "url": "https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand/pull/23",
 "author": {"login": "musyaree"},
 "headRefName": "docs/sprint-1-use-cases", "baseRefName": "main",
 "reviewDecision": "APPROVED",
 "statusCheckRollup": [{"__typename": "CheckRun", "name": "GitGuardian Security Checks",
                        "status": "COMPLETED", "conclusion": "SUCCESS"}]}
```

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
    `-- ui/
        |-- app.py          The app
        |-- pr_list.py      The list of PRs and the command line
        `-- pr_details.py   The details of one PR
```

| Function                          | File               | Job                                         | Req        |
|-----------------------------------|--------------------|---------------------------------------------|------------|
| `run_gh()`                        | `gh.py`            | Run `gh` and return its JSON output         | R1, R2, R3 |
| `user_message()`                  | `gh.py`            | Turn a `gh` error into a message from the use cases | R1, R2, R3 |
| `check_result()`                  | `checks.py`        | Get the result of one check                 | R1, R2     |
| `overall_status()`                | `checks.py`        | Get one word for all checks of a PR         | R1         |
| `list_open()`                     | `pull_requests.py` | Get the open PRs                            | R1         |
| `get_pr()`                        | `pull_requests.py` | Get one PR by its number                    | R2         |
| `review_label()`                  | `pull_requests.py` | Turn `reviewDecision` into a word           | R2         |
| `repo_name()`                     | `pull_requests.py` | Get the name of the repository              | R1         |
| `get_url()`                       | `pull_requests.py` | Get the page URL of a PR                    | R3         |
| `parse_command()`                 | `commands.py`      | Split a typed command into its name and PR number | R1, R2, R3 |
| `open_page()`                     | `browser.py`       | Open a PR page and return the answer        | R3         |
| `PRListScreen.on_input_submitted()` | `ui/pr_list.py`  | Run the typed command and show the answer   | R1, R2, R3 |
| `PRListScreen.show_list()`        | `ui/pr_list.py`    | Show the list, or why it is empty           | R1         |
| `PRListScreen.view_pr()`          | `ui/pr_list.py`    | Get the typed or chosen PR and show its details | R2     |
| `PRListScreen.open_pr()`          | `ui/pr_list.py`    | Open the typed or chosen PR                 | R3         |
| `PRDetails.show_pr()`             | `ui/pr_details.py` | Show the details of one PR                  | R2         |

- `list_open()` gets all open PRs. `get_pr()` gets one PR by its number, also a
  PR that is merged or closed. Both return the same `PullRequest`, with `number`,
  `title`, `url`, `author`, `head`, `base`, `review` and `checks` (a list of
  `Check` with `name` and `result`). Its `status` property gives the word for the
  Checks column.
- Each command runs a method named `command_<name>()` in `PRListScreen`, for
  example `command_view()`. A new command only needs a line in `USAGE` and this
  method. The app stops at start if a command in `USAGE` has no method.
