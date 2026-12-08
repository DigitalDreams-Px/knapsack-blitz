# 0/1 Knapsack Blitz: Fastest Solver Wins

[![competition](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/DigitalDreams-Px/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/DigitalDreams-Px/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 standard library, built for
speed. It reads the batch of cases from `/input/<id>.in` and writes one
optimal total value per case to `/output/<id>.out`.

## How it works

For each case the solver picks the cheapest exact method the case admits:

- **Every usable item fits** — the answer is just the sum of the values.
- **Small capacity** — DP over capacities, one C-speed list comprehension
  per item.
- **Small total value** — DP over values (minimum weight per value), same
  single-comprehension update.
- **Few usable items (n ≤ 30)** — meet in the middle with a pruned,
  non-dominated left half and binary search.
- **Anything else** — a Pareto-frontier DP fallback (should not be needed:
  every case in the bounty meets one of the four bounds above).

Zero-value and overweight items are dropped first (they can never improve
an answer). The solver is deterministic: repeated runs on the same input
produce byte-identical output.

## Layout

- `main.py` — the solver (entrypoint)
- `LICENSE` — MIT

## Local check

With the kit's examples mounted as `/input` / `/output`, the solver passes
all four public examples, including the 20-case practice test in ~0.1 s on
this machine.
