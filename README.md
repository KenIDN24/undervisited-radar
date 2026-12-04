# Undervisited Radar: Rank the Next Roblox Breakout

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/KenIDN24/undervisited-radar/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/KenIDN24/undervisited-radar/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

A make.fun entry: an offline Python program that reads one snapshot of
Roblox game records and ranks the under-25,000-visit games most likely to
pass 100,000 visits within the next 30 days.

## How it works

Two rankers, averaged by rank:

1. A logistic-regression score over nine per-game features — recent
   level (mean of the last 3 daily visits), last-day level, log growth
   (last 3 days vs the prior 11), log-scale trend slope, a soft
   one-day-spike penalty, favorites share, session length, youth
   (days since release), and log total visits. Weights were fitted on
   the kit's 12 public practice snapshots.
2. A staying-power score: favorites share × session length × recent
   level. Games people favorite and stick with keep growing; games
   carried by a single spike day fade.

Week-kind handling: the program measures the whole platform's drift
(median recent-vs-prior growth over established games). On a week
whose platform drifts down hard (below 0.85 — the no-breakout weeks
in the practice set) it answers with an empty list, because any pick
on such a week scores 0 while an empty list scores 1. Otherwise it
outputs its top 10.

## Practice results (official checker, 2 s cap per case)

| case | kind | score | bar 0.4 |
|------|------|-------|---------|
| ex1 | example | 1.000 | pass |
| p01 | quiet | 0.085 | fail |
| p02 | quiet | 0.085 | fail |
| p03 | quiet | 0.249 | fail |
| p04 | normal | 0.220 | fail |
| p05 | normal | 0.176 | fail |
| p06 | normal | 0.155 | fail |
| p07 | viral | 0.209 | fail |
| p08 | viral | 0.505 | pass |
| p09 | viral | 0.066 | fail |
| p10 | none | 1.000 | pass |
| p11 | none | 1.000 | pass |
| p12 | none | 1.000 | pass |

Dev points: 36 / 100 (ex1 4 + p08 8 + p10–p12 8 each). Breakout-week
scores are low across every ranker tried (the simulation is noisy by
design); this ensemble was the best of ~15 variants tested, beating a
drift-only baseline, a slope-only baseline, the panel formula, and
either ranker alone. Runtime is ~0.07 s per snapshot, far inside the
2 s cap, and two runs are byte-identical.

## Run it

```sh
python3 main.py /input/p01.in /output/p01.out
```

With no arguments it processes every `*.in` file in `/input` (or
`$MAKEFUN_INPUT_DIR`) and writes the matching `*.out` files to
`/output` (or `$MAKEFUN_OUTPUT_DIR`). Python 3.13, standard library
only, no network, deterministic.

Referral: c8w480ny
