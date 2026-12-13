# Use Cases: PRLand

<img src="use_case_diagram.png" alt="Use case diagram" width="600">

## UC1: List Pull Requests
- **Actor:** Developer
- **Requirement:** R1
- **Precondition:** The app is installed on the developer's computer, and `gh` is installed
  and logged in with `gh auth login`
- **Main steps:**
  1. Developer runs the app inside a Git repository folder, or types `list` to get the list again
  2. App gets the open PRs of the current repository from GitHub
  3. App shows a list of the PRs with the number, title, and check status of each PR.
     If there are no open PRs, app shows `No open pull requests in <repository>`
- **Wrong input:**
  - Not inside a Git repository: app shows `This folder is not a Git repository`
  - No internet: app shows `Cannot connect to GitHub`
  - Unknown command: app shows `Unknown command. Commands: <list of commands>`

## UC2: View a Pull Request
- **Actor:** Developer
- **Requirement:** R2
- **Precondition:** The list (UC1) is shown
- **Main steps:**
  1. Developer types `view <number>`, or chooses a PR in the list (UC1) and types `view`
  2. App gets the PR from GitHub
  3. App shows the title, author, branch, review status, and each check with its result
  4. Developer types `list`, or presses a key binding, to go back to the list
- **Wrong input:**
  - Empty or not a number: app shows `Please enter a PR number`
  - PR not found: app shows `PR <number> not found`
  - No internet: app shows `Cannot connect to GitHub`

## UC3: Open a Pull Request in the Browser
- **Actor:** Developer
- **Requirement:** R3
- **Precondition:** The list (UC1) or the PR details (UC2) is shown
- **Main steps:**
  1. Developer types `open <number>`, or chooses a PR in the list (UC1) and types `open`
  2. App opens the PR page in the web browser
  3. App shows `Opened PR <number> in the browser`
- **Wrong input:**
  - Not a number, or `open` with no PR chosen: app shows `Please enter a PR number`
  - PR not found: app shows `PR <number> not found`
  - No internet: app shows `Cannot connect to GitHub`
  - Browser cannot be opened: app shows `Cannot open the browser. Link: <url>`

## UC4: Merge a Pull Request
- **Actor:** Developer
- **Requirement:** R4
- **Precondition:** The list (UC1) or the PR details (UC2) is shown
- **Main steps:**
  1. Developer types `merge <number>`, or chooses a PR in the list (UC1) or details (UC2) and types `merge`
  2. App gets the latest PR details from GitHub and checks that it is open, not a draft, and all checks pass
  3. App asks the developer to confirm the merge
  4. Developer types `yes`
  5. App checks that the PR has not changed since step 2, merges it on GitHub, saves the merge in the history, and shows `Merged PR <number>`
- **Wrong input:**
  - Empty or not a number: app shows `Please enter a PR number`
  - PR not found: app shows `PR <number> not found`
  - PR is already merged or closed: app shows `PR <number> is already merged` or `PR <number> is closed`
  - PR is a draft: app shows `Cannot merge PR <number>: PR is a draft`
  - Checks failed, pending, or none: app shows `Cannot merge PR <number>: checks failed`, `Cannot merge PR <number>: checks are still running`, or `Cannot merge PR <number>: no checks have passed`
  - Developer types anything other than `yes`: app shows `Merge cancelled`
  - PR changed since it was checked: app shows `PR <number> changed since it was checked. Run merge again`
  - History cannot be saved: app still merges, and adds `(could not save history: Cannot read the history file)` to the message
  - No internet: app shows `Cannot connect to GitHub`

## UC5: Clean Up After a Merged Pull Request
- **Actor:** Developer
- **Requirement:** R5
- **Precondition:** The app is open
- **Main steps:**
  1. Developer types `cleanup <number>`, or merges a PR (UC4) that has a local branch
  2. App checks on GitHub that the PR is merged, and finds its local branch and worktree
  3. App checks that the worktree has no unsaved changes, the branch has no commits that are not in the PR, and the branch is not checked out
  4. App asks `Delete branch <branch> and worktree <path>? (yes/no)`, leaving out the worktree when there is none
  5. Developer types `yes`
  6. App deletes the worktree and the branch, saves the clean-up in the history, and shows `Deleted branch <branch> and worktree <path>`, or `Deleted branch <branch>` when there was no worktree
- **Wrong input:**
  - Empty or not a number: app shows `Please enter a PR number`
  - PR not found: app shows `PR <number> not found`
  - PR is not merged: app shows `PR <number> is not merged. Nothing deleted`
  - No local branch: app shows `Nothing to clean up for PR <number>`
  - Worktree has unsaved changes: app shows `Worktree <path> has unsaved changes. Nothing deleted`
  - Branch has commits that are not in the PR: app shows `Branch <branch> has commits that are not in PR <number>. Nothing deleted`
  - Branch is checked out in this folder or the main folder: app shows `Branch <branch> is checked out. Switch to another branch first. Nothing deleted`
  - Worktree is locked: app shows `Worktree <path> is locked. Nothing deleted`
  - Developer types anything other than `yes`, or presses `Esc`: app shows `Clean up cancelled`
  - Worktree of the branch was added or removed after the question: app shows `PR <number> changed since it was checked. Run cleanup again. Nothing deleted`
  - git deletes the worktree but not the branch: app shows `Deleted worktree <path>, but not branch <branch>: <git error>`
  - History cannot be saved: app still deletes, and adds `(could not save history: Cannot read the history file)` to the message
  - No internet: app shows `Cannot connect to GitHub`

## UC6: View Action History
- **Actor:** Developer
- **Requirement:** R6
- **Precondition:** The app is open
- **Main steps:**
  1. Developer types `history`
  2. App reads the saved merges and clean-ups of the current repository
  3. App shows each action with its time, type, PR number, and title, the newest first
- **Wrong input:**
  - No history saved yet: app shows `No merges or clean-ups yet`
  - History file is damaged: app shows `Cannot read the history file`, and keeps running
