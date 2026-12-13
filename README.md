# PRLand

PRLand lets you check, merge and clean up GitHub pull requests without leaving
the terminal. It is a text-based app (TUI) built with Python and
[Textual](https://textual.textualize.io/), and it talks to GitHub through the
GitHub CLI (`gh`) and to your computer through `git`.

Without PRLand, merging a PR means opening the browser, finding the repository,
opening the Pull Requests tab, and afterwards deleting the old branch and
worktree by hand. PRLand does all of this from one screen.

Final project for Konsep Pengembangan Perangkat Lunak (KPPL), Informatics, ITS.

## Team

| Name                  | NRP        | GitHub                                                       |
|-----------------------|------------|--------------------------------------------------------------|
| Wistara Banyu Kayana  | 5025251098 | [wistarabanyukayana](https://github.com/wistarabanyukayana) |
| Faeyzar Ahnaf Musyarri | 5025251117 | [musyaree](https://github.com/musyaree)                     |

## Features

| Req | What you can do                                                             | Command            |
|-----|-----------------------------------------------------------------------------|--------------------|
| R1  | See the open PRs of the repository, with their check status                 | `list`             |
| R2  | See the details of a PR: author, branch, review and each check              | `view <number>`    |
| R3  | Open a PR page in the web browser                                           | `open <number>`    |
| R4  | Merge a PR, only when all its checks pass and you answer `yes`              | `merge <number>`   |
| R5  | Delete the local branch and worktree of a merged PR                         | `cleanup <number>` |
| R6  | See the merges and clean-ups you did in this repository                     | `history`          |

`view`, `open` and `merge` also work without a number: they use the PR chosen
in the list.

## Requirements

- **Python 3.10 or newer**
- **Git**
- **GitHub CLI (`gh`)**, logged in to your GitHub account
- A terminal

## Install and run

### 1. Install the tools

<table>
<tr><th>Ubuntu</th><th>Windows (PowerShell)</th></tr>
<tr><td>

```bash
sudo apt update
sudo apt install -y git python3 python3-venv
```

Install `gh` with the steps on
[GitHub CLI for Linux](https://github.com/cli/cli/blob/trunk/docs/install_linux.md).
The `gh` in Ubuntu's own package list can be too old.

</td><td>

```powershell
winget install --id Python.Python.3.12
winget install --id Git.Git
winget install --id GitHub.cli
```

Close the terminal and open a new one, so it finds the new programs.

</td></tr>
</table>

Then log in to GitHub (both systems) and follow the steps it shows:

```
gh auth login
```

### 2. Get PRLand and its library

<table>
<tr><th>Ubuntu</th><th>Windows (PowerShell)</th></tr>
<tr><td>

```bash
git clone https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand.git
cd kpplb_group25_prLand
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

</td><td>

```powershell
git clone https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand.git
cd kpplb_group25_prLand
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

</td></tr>
</table>

The commands call the Python inside `.venv` directly, so there is no need to
activate it.

### 3. Run it

PRLand works on the repository of the folder it is started in. To try it on
this repository, stay in the `kpplb_group25_prLand` folder:

| Ubuntu                          | Windows (PowerShell)                 |
|---------------------------------|--------------------------------------|
| `.venv/bin/python src/main.py`  | `.venv\Scripts\python src\main.py`   |

All PRs in this repository are already merged, so the list shows
`No open pull requests in 2627-Gasal-KPPL/kpplb_group25_prLand`. You can still
try `view 36`, `open 36` and `history`. To try `merge` and `cleanup`, use a
repository where you can merge, with a PR whose checks have passed.

To use it on another repository, go to that folder and give the full path to
PRLand. For example, if you cloned PRLand in your home folder:

| Ubuntu | Windows (PowerShell) |
|--------|----------------------|
| `cd ~/projects/my-repo` | `cd $HOME\projects\my-repo` |
| `~/kpplb_group25_prLand/.venv/bin/python ~/kpplb_group25_prLand/src/main.py` | `& $HOME\kpplb_group25_prLand\.venv\Scripts\python $HOME\kpplb_group25_prLand\src\main.py` |

Type `exit` or press `Ctrl+Q` to quit.

## Usage

| Key or command     | What it does                                      |
|--------------------|---------------------------------------------------|
| `↑` `↓`            | Choose a PR in the list, or scroll the details and history |
| `Enter`            | Run the typed command, or answer a question       |
| `Esc`              | Cancel a question, or go back to the list         |
| `list`             | Load the list of open PRs again                   |
| `view [number]`    | Show the details of a PR                          |
| `open [number]`    | Open the PR page in the browser                   |
| `merge [number]`   | Merge a PR after you answer `yes`                 |
| `cleanup <number>` | Delete the local branch and worktree of a merged PR |
| `history`          | Show the merges and clean-ups in this repository  |
| `exit`             | Quit                                              |

A number can be written as `24` or `#24`. Every question ends in `(yes/no)`,
only `yes` goes ahead, and any other answer cancels.

### Example: merge a PR and clean up after it

You worked on branch `add-login` in a worktree at `../wt-login`, opened PR #24,
and its checks have passed.

1. Start PRLand in the repository. The list shows the open PRs:

   ```
    #    Title                 Checks
    #24  Add login page        pass
    #23  Fix typo in README    fail
   ```

2. Type `view 24` to see the author, branch, review and each check. Press `Esc`
   to go back.
3. Type `merge 24`. PRLand checks the PR again and asks:

   ```
   Merge PR #24 (Add login page)? (yes/no)
   ```

4. Type `yes`. PR #24 leaves the list, and PRLand offers to clean up:

   ```
   Merged PR 24
   Delete branch add-login and worktree ../wt-login? (yes/no)
   ```

5. Type `yes`:

   ```
   Deleted branch add-login and worktree ../wt-login
   ```

6. Type `history` to see both actions, newest first, in your local time.

PRLand refuses when something is not safe, and says why. For example, it
shows `Cannot merge PR 23: checks failed` for PR #23, and it does not delete a
worktree with unsaved changes.

## Running the tests

Install the linter once, then run the linter and all 47 tests from the
repository folder:

| Ubuntu                                    | Windows (PowerShell)                          |
|-------------------------------------------|-----------------------------------------------|
| `.venv/bin/python -m pip install ruff`    | `.venv\Scripts\python -m pip install ruff`    |
| `.venv/bin/ruff check src tests`          | `.venv\Scripts\ruff check src tests`          |
| `.venv/bin/python -m unittest`            | `.venv\Scripts\python -m unittest`            |

- **Unit tests** check single functions, such as the merge rules.
- **Headless UI tests** type commands into the app without a real terminal.
  `gh`, `git` and the browser are replaced by fakes, so the tests do not need
  the internet or a GitHub login, and give the same result every time.
- **Clean up tests** run real `git` in temporary repositories.

The test cases T1–T60, with their expected and actual results, are in
[docs/05_testing.md](docs/05_testing.md). GitHub Actions runs the linter and
the tests on Ubuntu and Windows, with Python 3.10 and 3.12, for every pull
request ([.github/workflows/ci.yml](.github/workflows/ci.yml)).

## Architecture

PRLand is built in layers. Each layer uses only the layers below it:

```mermaid
flowchart TB
    user(["Developer in the terminal"])

    subgraph prland ["PRLand"]
        direction TB
        ui["<b>Screens</b><br/>ui/: PR list, PR details, history, command line"]
        rules["<b>Feature rules</b><br/>commands, pull_requests, checks,<br/>merge, cleanup, history"]
        access["<b>Running other programs</b><br/>gh.py, git.py, browser.py<br/>turn their errors into messages"]
        ui --> rules --> access
    end

    user --> ui
    access --> gh["gh CLI → GitHub"]
    access --> git["git → local repository"]
    access --> browser["Web browser"]
    rules --> file[("~/.prland/history.json")]
```

The history is saved on your computer, not on GitHub. The full
design, with every module and function, is in [docs/04_design.md](docs/04_design.md).

## Project documents

| Document                                                 | Contents                                     |
|----------------------------------------------------------|----------------------------------------------|
| [01_plan.md](docs/01_plan.md)                            | Problem, users, SDLC method, tasks, schedule |
| [02_requirements.md](docs/02_requirements.md)            | Requirements R1–R6                           |
| [03_use_case/use_cases.md](docs/03_use_case/use_cases.md) | Use cases UC1–UC6 and the use case diagram   |
| [04_design.md](docs/04_design.md)                        | Commands, data storage, code structure       |
| [05_testing.md](docs/05_testing.md)                      | Test cases T1–T60 and their results          |

## How we worked

- **Agile, two sprints.** Sprint 1 built the features that only read (list,
  view, open). Sprint 2 built the ones that change things (merge, clean up,
  history), after learning from Sprint 1.
- **Each step on its own branch**, merged into `main` through a pull request.
- **Every pull request was reviewed and tested by the other member** before it
  was merged. The tests found real bugs, for example T7 (`view ²`) and T54
  (the message without the PR number).
- **Short commit messages** that say what changed, such as
  `fix: show the PR number when GitHub refuses a changed PR`.
- **ruff** keeps one code style, and **CI** reruns every test on each change.

## Troubleshooting

| Message                                      | What to do                                                      |
|----------------------------------------------|-----------------------------------------------------------------|
| `The gh command is not installed`            | Install the GitHub CLI (step 1), then open a new terminal       |
| `The git command is not installed`           | Install Git (step 1), then open a new terminal                  |
| A message that asks you to run `gh auth login` | Run `gh auth login`                                       |
| `This folder is not a Git repository`        | Start PRLand inside a folder that is a clone of a GitHub repository |
| `no git remotes found`                       | The folder is a Git repository, but not linked to GitHub. Start PRLand in a clone of a GitHub repository |
| `Cannot connect to GitHub`                   | Check the internet connection, then type `list`                 |
| `Cannot merge PR <n>: no checks have passed` | PRLand merges only PRs whose checks passed. The repository needs CI, such as GitHub Actions |
| The screen looks broken on Windows           | Use Windows Terminal instead of the old Command Prompt window   |
