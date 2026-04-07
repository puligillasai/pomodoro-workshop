---
id: 008
status: todo
title: "pomodoro log --tag TAG filters by #tag in label"
---

## Acceptance

- Tags are extracted from labels as any whitespace-separated token starting with `#` (e.g. `report #work` has the tag `work`).
- `pomodoro log --tag work` only shows entries whose label contains `#work`.
- Tag comparison is case-insensitive.

## What you must do

1. Add a `--tag` flag to `pomodoro log`.
2. Implement the tag extraction (or filter on the raw label — both work).
3. Add tests with mixed tagged entries — assert only matching ones appear.
4. All previous tests must still pass.

## Why

Labels freeform are unsearchable. Tags make them queryable.
