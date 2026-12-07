# Design: PRLand

PRLand is a terminal app made with Python and [Textual](https://textual.textualize.io).
It gets PR data by running the GitHub CLI (`gh`).

## Commands
The app shows the list of open PRs, and a command line under it.
The user types a command and presses `Enter`. The app answers in the line above
the command line.

| Command          | What it does                           | Example   |
|------------------|----------------------------------------|-----------|
| `list`           | Get the list of open PRs again         | `list`    |
| `open <number>`  | Open a PR in the browser               | `open 24` |
| `open`           | Open the PR chosen in the list         | `open`    |
| `exit`           | Close the app                          | `exit`    |
<!-- Faeyzar: add view <number> and view (UC2) here -->

| Key     | What it does            |
|---------|-------------------------|
| `↑` `↓` | Choose a PR in the list |

Example:
```
 #    Title                      Checks
 #24  Add list of PRs            pass
 #25  Open a PR in the browser   pending
 Opened PR 24 in the browser
 > open 24
```

## Data Storage
PRLand saves nothing. It gets the open PRs from `gh pr list --json` every time
the list is shown. The list shows at most 100 PRs, the newest first. One PR looks like this:
```json
{"number": 24, "title": "Add list of PRs",
 "url": "https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand/pull/24",
 "statusCheckRollup": [{"__typename": "CheckRun", "status": "COMPLETED", "conclusion": "SUCCESS"}]}
```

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
        `-- pr_list.py      The list of PRs and the command line
```

| Function                          | File               | Job                                         | Req        |
|-----------------------------------|--------------------|---------------------------------------------|------------|
| `run_gh()`                        | `gh.py`            | Run `gh` and return its JSON output         | R1, R2, R3 |
| `user_message()`                  | `gh.py`            | Turn a `gh` error into a message from the use cases | R1, R2, R3 |
| `check_result()`                  | `checks.py`        | Get the result of one check                 | R1, R2     |
| `overall_status()`                | `checks.py`        | Get one word for all checks of a PR         | R1         |
| `list_open()`                     | `pull_requests.py` | Get the open PRs                            | R1         |
| `repo_name()`                     | `pull_requests.py` | Get the name of the repository              | R1         |
| `get_url()`                       | `pull_requests.py` | Get the page URL of a PR                    | R3         |
| `parse_command()`                 | `commands.py`      | Split a typed command into its name and PR number | R1, R2, R3 |
| `open_page()`                     | `browser.py`       | Open a PR page and return the answer        | R3         |
| `PRListScreen.on_input_submitted()` | `ui/pr_list.py`  | Run the typed command and show the answer   | R1, R2, R3 |
| `PRListScreen.show_list()`        | `ui/pr_list.py`    | Show the list, or why it is empty           | R1         |
| `PRListScreen.open_pr()`          | `ui/pr_list.py`    | Open the typed or chosen PR                 | R3         |
