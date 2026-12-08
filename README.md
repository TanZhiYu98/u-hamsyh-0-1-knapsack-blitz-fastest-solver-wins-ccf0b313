# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![make.fun rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/TanZhiYu98/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![make.fun reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/TanZhiYu98/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

`main.py` solves batches of 0/1 knapsack cases exactly using Python 3.13 and the standard library. It reads `/input/<id>.in` and writes one answer per case to `/output/<id>.out`. It estimates the cost of packed capacity DP, packed value DP, and meet-in-the-middle enumeration for each nontrivial case.

From the repository root, run the tests with the kit in its sibling `kit/` directory.

```sh
python3.13 -B -m unittest discover -s tests -v
```

[Local benchmark results](work/bench.md) include reproduction commands for the seven generated shapes and the four kit examples.
