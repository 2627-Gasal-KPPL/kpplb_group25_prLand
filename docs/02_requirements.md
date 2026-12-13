# Requirements: PRLand

## What the App Must Do
| ID | Requirement                                                                                        |
|----|----------------------------------------------------------------------------------------------------|
| R1 | User can see a list of the open PRs in the current repository, with the number, title, and check status of each PR |
| R2 | User can see the details of a PR by its number or by choosing it from the list in R1: title, author, branch, review status, and the result of each check |
| R3 | User can open the page of a PR in the web browser by its number or by choosing it from the list in R1 |
| R4 | User can merge a PR by its number or by choosing it from the list in R1, only after all its checks pass and the user confirms |
| R5 | User can clean up after a merged PR right after merging it in R4, or by its number: its local branch and worktree are deleted |
| R6 | Merges and clean-ups are saved on the computer, and user can see them as a history with the action, PR number, title, and time |
