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

<!-- Faeyzar: add Sprint 1 tests for R1 and R3 (Issue #10) here -->
