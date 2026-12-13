# Testing: PRLand

## Sprint 1 — View a PR (R2 / UC2)
Tested by Wistara on the `sprint1-view-pr-details` / `main` build using Textual headless runs (`PRLandApp().run_test()`).

| ID | Requirement | Case | Input / Steps | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| T1 | R2 | View PR by number | Type `view 23` | Shows title, author, branch, review status, and checks for PR #23 | Showed `PR #23: docs: add sprint 1 use cases and diagram`, `Author: musyaree`, `Branch: docs/sprint-1-use-cases → main`, `Review: Approved`, and `GitGuardian Security Checks: pass` | Pass |
| T2 | R2 | View merged PR with `#` prefix | Type `view #22` | Shows details of merged PR #22 | Showed `PR #22: feat: Add Sprint 1 requirements for R1-R3` and its details | Pass |
| T3 | R2 | View chosen PR from list | Select PR #23 in list, type `view` | Shows details of chosen PR #23 | Showed details of PR #23 | Pass |
| T4 | R2 | Scroll and return with `Esc` or `list` | Press `↓` on details, press `Esc`; also type `list` from details | Details scroll; `Esc` and `list` return to the PR list | `↓` scrolled details; both `Esc` and `list` hid details and returned to the list | Pass |
| T5 | R2 | PR with no checks | View PR with empty `statusCheckRollup` (mocked `gh` response) | Shows `No checks` instead of a checks table | Showed `No checks` | Pass |
| T6 | R2 | Non-numeric or zero PR number | Type `view abc`, `view 0`, `view 1 2` | App shows `Please enter a PR number` | Showed `Please enter a PR number` for all three | Pass |
| T7 | R2 | Unicode digit `²` | Type `view ²` | App shows `Please enter a PR number` | Initially failed during PR #25 review (`invalid literal for int()`). Re-tested after fix `c29e4e6`: showed `Please enter a PR number` | Pass |
| T8 | R2 | `view` with empty list | Empty PR list, type `view` | App shows `Please enter a PR number` | Showed `Please enter a PR number` | Pass |
| T9 | R2 | PR not found | Type `view 999999` | App shows `PR 999999 not found` | Showed `PR 999999 not found` | Pass |
| T10 | R2 | Offline / cannot reach GitHub | Type `view 23` when `gh` cannot connect (mocked `GhError`) | App shows `Cannot connect to GitHub` | Showed `Cannot connect to GitHub` | Pass |

## Sprint 1 — List PRs (R1 / UC1)
Tested by Faeyzar on `main` (`8eb40f2`) with Textual headless runs (`tests/test_list_prs.py`), with `gh` mocked.

| ID | Requirement | Case | Input / Steps | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| T11 | R1 | List with number, title and checks | Start the app. Open PRs have checks that passed, failed, are still running, are stale, or none | Each row shows `#<number>`, the title, and `pass`, `fail`, `pending` or `none`; a stale check counts as `fail` | `#28` stale: `fail`, `#27` none: `none`, `#26` running: `pending`, `#24` passed: `pass`, `#23` failed and running: `fail` | Pass |
| T12 | R1 | `list` gets the PRs again | A new PR is opened, then type `list` | The new PR is at the top | Showed `#29  New PR  none` at the top | Pass |
| T13 | R1 | No open PRs | Start the app with no open PRs | `No open pull requests in 2627-Gasal-KPPL/kpplb_group25_prLand`; the command line stays at the bottom | First failed: the command line moved to the top of the screen. Re-tested after fix `c55510d`: showed that message, list hidden, command line at the bottom | Pass |
| T14 | R1 | Not in a Git repository | Start the app when `gh` says `not a git repository` | `This folder is not a Git repository`; the command line stays at the bottom | Showed `This folder is not a Git repository`, command line at the bottom | Pass |
| T15 | R1 | Offline | Start the app when `gh` says `error connecting to api.github.com` | `Cannot connect to GitHub`; the command line stays at the bottom | Showed `Cannot connect to GitHub`, command line at the bottom | Pass |
| T16 | R1 | Unknown command | Type `foo` | `Unknown command. Commands: <list of commands>` | Showed `Unknown command. Commands: list, view <number>, open <number>, exit` | Pass |
| T25 | R1 | `gh` takes too long | Start the app when `gh` does not answer in time | `Cannot connect to GitHub`; the command line stays at the bottom | Showed `Cannot connect to GitHub`, command line at the bottom | Pass |
| T26 | R1 | Offline after an empty list | No open PRs, then `gh` cannot connect when asked for the repository name | `Cannot connect to GitHub` | Showed `Cannot connect to GitHub` | Pass |

## Sprint 1 — Open a PR in the browser (R3 / UC3)
Tested by Faeyzar on `main` (`8eb40f2`) with Textual headless runs (`tests/test_open_pr.py`), with `gh` and the browser mocked.

| ID | Requirement | Case | Input / Steps | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| T17 | R3 | Open by number | Type `open 24` | Browser opens PR 24 with the URL from the list, without asking `gh`; app shows `Opened PR 24 in the browser` | Opened PR 24's URL without asking `gh`, showed `Opened PR 24 in the browser` | Pass |
| T18 | R3 | Open the chosen PR | Press `↓` to choose #27, type `open` | Browser opens PR 27 | Opened PR 27's URL, showed `Opened PR 27 in the browser` | Pass |
| T19 | R3 | Open from the PR details | Type `view 25`, then `open` | Browser opens PR 25 | Opened PR 25's URL, showed `Opened PR 25 in the browser` | Pass |
| T20 | R3 | Not a number | Type `open abc`, `open 0`, `open 1 2`, `open ²` | `Please enter a PR number`, browser not opened | All four showed `Please enter a PR number`, browser not opened | Pass |
| T21 | R3 | `open` with an empty list | No open PRs, type `open` | `Please enter a PR number` | Showed `Please enter a PR number` | Pass |
| T22 | R3 | PR not found | Type `open 999999` | `PR 999999 not found`, browser not opened | Showed `PR 999999 not found` | Pass |
| T23 | R3 | Offline | Type `open 30` (not in the list) when `gh` cannot connect | `Cannot connect to GitHub` | Showed `Cannot connect to GitHub` | Pass |
| T24 | R3 | Browser cannot open | Type `open 24` when the browser fails | `Cannot open the browser. Link: <url>` | Showed `Cannot open the browser. Link: https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand/pull/24` | Pass |
| T27 | R3 | Number with `#` | Type `open #24` | Browser opens PR 24 | Opened PR 24's URL | Pass |
| T28 | R3 | Open after going back | Type `view 25`, press `Esc`, type `open` | Browser opens the PR chosen in the list (#28), not #25 | Opened PR 28's URL | Pass |
| T29 | R3 | Browser takes too long | Type `open 24` when the browser does not answer in time | `Cannot open the browser. Link: <url>` | Showed `Cannot open the browser. Link: https://github.com/2627-Gasal-KPPL/kpplb_group25_prLand/pull/24` | Pass |


## Sprint 2 — Clean Up After a Merged PR (R5 / UC5)
Tested by Wistara on `main` (`b9e0f5a`) with Textual headless runs and temporary git repositories (`tests/test_cleanup_pr.py`), with `gh` (`pull_requests.get_pr`, `list_open`, `repo_name`, `merge.run_gh_text`) mocked and `HISTORY_PATH` pointed to a temporary file.

| ID | Requirement | Case | Input / Steps | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| T30 | R5 | Clean up branch and worktree (`cleanup 25`) | Merged PR #25 has local branch `feat` and worktree `../wt-feat`; type `cleanup 25`, then `yes` | Asks `Delete branch feat and worktree ../wt-feat? (yes/no)`; deletes both, records `"cleanup"` in history, shows `Deleted branch feat and worktree ../wt-feat` | Deleted `../wt-feat` and `feat`, recorded `"cleanup"` in `history.json`, showed `Deleted branch feat and worktree ../wt-feat` | Pass |
| T31 | R5 | Cancel clean up (`no` and `Esc`) | Type `cleanup 25`, then `no`; repeat and press `Esc` | Shows `Clean up cancelled` and deletes nothing | Both `no` and `Esc` showed `Clean up cancelled`; worktree and branch kept | Pass |
| T32 | R5 | Clean up branch only and from subfolder | Run from `sub/` inside repo with worktree; then remove worktree and run `cleanup 25` → `yes` | Subfolder still shows `../wt-feat`; without worktree, prompt omits worktree and shows `Deleted branch feat` | Subfolder showed `Delete branch feat and worktree ../wt-feat? (yes/no)`; without worktree showed `Delete branch feat? (yes/no)` and `Deleted branch feat` | Pass |
| T33 | R5 | Post-merge clean up offer | Type `merge 25` → `yes` when PR #25 has local branch `feat`, then `yes` | Shows `Merged PR 25` + `Delete branch feat? (yes/no)`, then deletes `feat` and records both `"merge"` and `"cleanup"` | Showed merge + clean-up prompt, deleted `feat`, and recorded `["merge", "cleanup"]` | Pass |
| T34 | R5 | Post-merge with no local branch, and offline after merge | Merge PR with no local branch; then merge PR when `gh` is offline afterwards | No local branch shows only `Merged PR 25` (extra `yes` does not answer clean up); offline shows `Merged PR 25` + `Cannot connect to GitHub` once | Showed `Merged PR 25` alone; extra `yes` gave `Unknown command...`; offline showed `Merged PR 25\nCannot connect to GitHub` | Pass |
| T35 | R5 | Missing or invalid PR number | Type `cleanup`, `cleanup abc`, `cleanup 0` | `Please enter a PR number` | All three showed `Please enter a PR number` | Pass |
| T36 | R5 | PR not found or offline | Type `cleanup 999999`; type `cleanup 25` when `gh` is offline | `PR 999999 not found`; `Cannot connect to GitHub` | Showed `PR 999999 not found` and `Cannot connect to GitHub` | Pass |
| T37 | R5 | PR not merged, or no local branch (including prefix collision) | Type `cleanup 25` for `OPEN` PR; type `cleanup 25` for branch `other` when `other/x` exists | `PR 25 is not merged. Nothing deleted`; `Nothing to clean up for PR 25` | Showed `PR 25 is not merged. Nothing deleted` and `Nothing to clean up for PR 25` | Pass |
| T38 | R5 | Unsaved changes, unpushed commits, checked-out branch, or locked worktree | Test dirty worktree, `tip != headRefOid`, checked-out `feat`, and locked worktree | Refuses with exact `... Nothing deleted` message and deletes nothing | Showed `Worktree ../wt-feat has unsaved changes. Nothing deleted`, `Branch feat has commits that are not in PR 25. Nothing deleted`, `Branch feat is checked out. Switch to another branch first. Nothing deleted`, and `Worktree ../wt-feat is locked. Nothing deleted` | Pass |
| T39 | R5 | Changed after question asked, prunable worktree, and damaged history | Add unsaved file before typing `yes`; then delete `../wt-feat` by hand and write `{broken` to `history.json` before `cleanup 25` → `yes` | Late change aborts with `... Nothing deleted`; prunable worktree still deletes `feat` and reports damaged history | Late change kept worktree; after deleting `../wt-feat`, `cleanup 25` → `yes` deleted `feat` and showed `Deleted branch feat (could not save history: Cannot read the history file)` | Pass |

## Sprint 2 — View Action History (R6 / UC6)
Tested by Wistara on `main` (`b9e0f5a`) with Textual headless runs (`tests/test_history.py`), with `gh` (`list_open`, `repo_name`) mocked and `HISTORY_PATH` pointed to a temporary file.

| ID | Requirement | Case | Input / Steps | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| T40 | R6 | Show repo history newest first, `view` without number, and `Esc` back | Save `merge` and `cleanup` for current repo plus an entry for `other/repo`; type `history`, then `view`, then `Esc` | Shows `Cleaned up` before `Merged` in local time, hides `other/repo`; `view` shows `Please enter a PR number`; `Esc` returns to list | Rendered `Cleaned up` above `Merged` for `#25` in local time without `other/repo`; `view` showed `Please enter a PR number`; `Esc` hid `HistoryView` | Pass |
| T41 | R6 | Empty history | Missing `history.json`, or file with only `other/repo` entries; type `history` | `No merges or clean-ups yet` | Both cases showed `No merges or clean-ups yet` | Pass |
| T42 | R6 | Damaged history file | Write `{broken`, `{}`, missing-field entry, and invalid-timestamp entry; type `history`, then `list` | Shows `Cannot read the history file` and app keeps running | All four showed `Cannot read the history file`; `list` still worked afterwards | Pass |
| T43 | R6 | Offline | Type `history` when `repo_name()` raises `GhError("Cannot connect to GitHub")` | `Cannot connect to GitHub` | Showed `Cannot connect to GitHub` | Pass |

## Sprint 2 — Merge a PR (R4 / UC4)
Tested by Faeyzar on `sprint2-test-merge` (fix `c5820f2`) with Textual headless runs (`tests/test_merge_pr.py`), with `gh` and `git` mocked and the history file in a temporary folder.

| ID | Requirement | Case | Input / Steps | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| T44 | R4 | Merge by number | Type `merge 24`, then `yes` | Asks `Merge PR #24 (Passing checks)? (yes/no)`; runs `gh pr merge 24 --merge --match-head-commit sha24`; shows `Merged PR 24`; #24 leaves the list; the merge is saved in the history | As expected; history has `merge`, the repository, PR 24 and branch `branch-24` | Pass |
| T45 | R4 | Merge the chosen PR | Press `↓` three times to choose #24, type `merge` | Asks about PR #24 | Asked `Merge PR #24 (Passing checks)? (yes/no)` | Pass |
| T46 | R4 | Merge from the PR details | Type `view 24`, `merge`, then `yes` | Asks about PR #24, merges it, and goes back to the list | Showed `Merged PR 24` on the list | Pass |
| T47 | R4 | Cancel | Type `merge 24`, then answer `no`, `y` or nothing; also press `Esc` on the question | The question is asked each time; then `Merge cancelled`; nothing merged or saved | All four showed the question, then `Merge cancelled`; `gh pr merge` was not run; no history file | Pass |
| T48 | R4 | Not a number | Type `merge abc`, `merge 0`, `merge 1 2`, `merge ²`; `merge` with an empty list | `Please enter a PR number` | Showed `Please enter a PR number` for all five | Pass |
| T49 | R4 | PR not found | Type `merge 999999` | `PR 999999 not found` | Showed `PR 999999 not found` | Pass |
| T50 | R4 | Already merged or closed | Type `merge 25` (merged), `merge 22` (closed) | `PR 25 is already merged`, `PR 22 is closed` | Showed both messages | Pass |
| T51 | R4 | Draft | Type `merge 21` (a draft) | `Cannot merge PR 21: PR is a draft` | Showed that message | Pass |
| T52 | R4 | Checks not passed | Type `merge 23` (failed), `merge 28` (stale), `merge 26` (running), `merge 27` (none) | `Cannot merge PR 23: checks failed`, `Cannot merge PR 28: checks failed`, `Cannot merge PR 26: checks are still running`, `Cannot merge PR 27: no checks have passed`; nothing merged | Showed the four messages; `gh pr merge` was not run | Pass |
| T53 | R4 | PR changed before `yes` | Type `merge 24`; a new commit is pushed; type `yes` | `PR 24 changed since it was checked. Run merge again`; nothing merged | Showed that message; `gh pr merge` was not run | Pass |
| T54 | R4 | GitHub refuses a changed PR | Type `merge 24`, `yes`; a commit is pushed after the app checks again, so `gh pr merge` says `Head branch was modified` | `PR 24 changed since it was checked. Run merge again`; nothing saved | First failed: showed `PR changed since it was checked. Run merge again` without the number. Re-tested after fix `c5820f2`: showed `PR 24 changed since it was checked. Run merge again` | Pass |
| T55 | R4 | Offline when merging | Type `merge 24`, `yes`; `gh pr merge` cannot connect | `Cannot connect to GitHub`; nothing saved | `gh pr merge` was run and failed; showed `Cannot connect to GitHub`; no history file | Pass |
| T56 | R4 | History cannot be saved | History file contains `{broken`; merge PR 24 | `Merged PR 24 (could not save history: Cannot read the history file)`; the file is not overwritten | As expected; the file still contains `{broken` | Pass |
| T57 | R4, R5 | Offer clean up after the merge | PR 24's branch exists locally; merge it, then answer `no` | `Merged PR 24` and `Delete branch branch-24? (yes/no)`; `no` shows `Clean up cancelled` and deletes nothing | As expected; `git branch -D` was not run | Pass |
| T58 | R4 | PR merged or failed before `yes` | Type `merge 24`; someone else merges it, or a check fails; type `yes` | `PR 24 is already merged`, or `Cannot merge PR 24: checks failed`; nothing merged | Showed each message; `gh pr merge` was not run | Pass |
| T59 | R4 | Merge the last open PR | Only #24 is open; merge it | `Merged PR 24` and `No open pull requests in 2627-Gasal-KPPL/kpplb_group25_prLand` under it | Showed both lines | Pass |
| T60 | R4, R5 | Clean up not possible after the merge | PR 24's local branch has a commit that was never pushed; merge it | `Merged PR 24` and `Branch branch-24 has commits that are not in PR 24. Nothing deleted` under it; no question | Showed both lines and no question | Pass |
