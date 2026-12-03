# Project Plan: PRLand

## Problem and Users
To check or merge a PR, developers have to open a browser, go to GitHub,
open the repository, and open the Pull Requests tab. After merging, they
also have to delete old branches and worktrees by hand.
PRLand is for developers who usually work in the terminal.

## SDLC Method
Agile, with two sprints. Sprint 1 builds the features that only read PRs:
list PRs, view a PR, and open a PR in the browser. Sprint 2 builds the
features that change things: merge a PR and clean up after it, plus a
history of those actions. Merging and deleting are riskier, so we build
them after we learn from Sprint 1.

## Members and Tasks
| Member  | Tasks                                                                                     |
|---------|-------------------------------------------------------------------------------------------|
| Wistara | Sprint 1: requirements, design, code (list PRs, open in browser). Sprint 2: use case, design, code (merge) |
| Faeyzar | Sprint 1: use case, design, code (view a PR). Sprint 2: requirements, design, code (clean up, history) |
| Both    | Test each other's features, README, slides

## Schedule
| Day   | Step                                    | Output                                |
|-------|-----------------------------------------|---------------------------------------|
| 1-2   | Plan                                    | 01_plan.md                            |
| 3     | Sprint 1: Requirements, use case        | 02_requirements.md, 03_use_case/      |
| 4     | Sprint 1: Design                        | 04_design.md                          |
| 5-6   | Sprint 1: Code                          | src/                                  |
| 7     | Sprint 1: Test                          | 05_testing.md                         |
| 8     | Sprint 2: Requirements, use case, design | updated 02, 03, 04                   |
| 9-11  | Sprint 2: Code                          | src/                                  |
| 12    | Sprint 2: Test                          | updated 05_testing.md                 |
| 13-14 | Submit                                  | README.md, slides.pdf                 |