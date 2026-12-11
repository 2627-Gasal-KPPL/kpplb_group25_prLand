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
