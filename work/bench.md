# Local CPU benchmark

CPython 3.13.18 on an AMD EPYC 9D25. Each line reports five `process_time_ns` samples of `main.run`, including parsing and file I/O. `total` measures five whole-directory runs separately. These measurements exclude interpreter startup.

From the repository root:

```sh
python3.13 -B tools/gen.py ./bench-input
python3.13 -I -B tools/bench.py ./bench-input
python3.13 -I -B tools/bench.py ../kit/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit/examples/input
```

## Seven generated shapes

The generator uses seed 42. It models tiny cases, all-fit cases (including filtering overweight items), heavy-item filtering, many duplicate weights, larger capacity DP, small-value DP, and 26–30-item meet-in-the-middle cases. The capacity-DP case uses values near weight plus 800, and the small-value cases use 30% of total weight, matching their descriptions in the kit.

```text
s1.in: 8.511 ms (min 8.214, max 10.696)
s2.in: 17.409 ms (min 16.978, max 19.038)
s3.in: 19.763 ms (min 19.651, max 19.887)
s4.in: 20.610 ms (min 13.331, max 31.569)
s5.in: 8.903 ms (min 8.844, max 9.546)
s6.in: 26.950 ms (min 26.498, max 27.113)
s7.in: 65.766 ms (min 64.993, max 66.919)
total: 161.057 ms (min 159.614, max 164.983)
```

## Kit public examples

```text
ex1-brief.in: 0.118 ms (min 0.076, max 0.271)
ex2-brief.in: 0.062 ms (min 0.049, max 0.096)
ex3-edges.in: 0.090 ms (min 0.075, max 0.168)
p1-practice.in: 16.933 ms (min 16.806, max 17.334)
total: 16.980 ms (min 16.890, max 17.610)
```

Every generated file was within 150 ms and the public-example total was within the 100 ms target and the 400 ms ceiling. The initial dispatch met both budgets, so no tuning was needed.
