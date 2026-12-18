# Maintaining the [solution dashboard](../DASHBOARD.md)

LeetHub uploads numbered folders, solution files, HTML problem descriptions,
the root README topic block and stats.json in separate commits. Leave them
in place. The static Dashboard markers above the topic block contain navigation
only. If LeetHub replaces the entire README, restore those lines outside its
markers. Existing topic URLs may use master. The parser uses their labels,
and generated links resolve relative to the current checkout.

## Data and ownership

Run from a full checkout with Python 3.10 or newer. No packages are required.

```sh
python3 -B -m unittest discover -s tests
python3 -B scripts/generate_dashboard.py
git status --short
git diff -- DASHBOARD.md difficulty topics
```

The generator owns DASHBOARD.md and marked Markdown pages in difficulty/
and topics/. It removes obsolete marked pages. Keep manual notes elsewhere.
It recognizes numbered slug directories with known source extensions or
non-Markdown files recorded in stats.json under leetcode.shas[folder].
It counts numeric IDs once, links the first sorted directory and combines
all source links and tags. Difficulty comes from the per-folder difficulty
field or the description heading. Titles and LeetCode URLs come from the
description anchor. Unknown indicates unavailable data. Aggregate counters
are ignored because uploads can be incomplete.

Shares use all unique problems as denominator. Topics and languages overlap.
Recent entries use first Git additions of currently present solution paths,
up to five in reverse history order. Renames or rewritten history may change
this order. Shallow clones omit this section.

## Publishing and recovery

The workflow runs for numbered folders, stats, README, generator or workflow
changes on main, or via Actions → Update dashboard → Run workflow on main.
Enable Actions, allow actions/checkout and permit the built-in GITHUB_TOKEN
to write contents on main. No personal token is needed. If repository rules
require pull requests, use a reviewed PR publishing workflow before enabling
automatic writes. Protect workflow and Python changes through code review.

Runs serialize, fetch main, test, generate and stage only output paths.
Unchanged output exits cleanly. Generated paths are outside push filters.
A rejected push triggers a fresh build from main, up to four attempts.
No force push is used. Intermediate uploads can temporarily show missing
metadata until the next relevant push.

Check the failed step in Actions. For permission errors review branch rules
and token policy. For repeated races rerun after uploads settle. For missing
data inspect topic markers, folder labels, HTML headers and JSON syntax.
For output conflicts inspect symlinks and unmarked files before moving
manual notes. Extend LANG or the metadata parsers with matching fixtures in
tests/test_dashboard.py. Update push filters if adding new inputs.
