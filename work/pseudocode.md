# 0/1 Knapsack Blitz Solver Implementation Plan

> **For agentic workers:** Implement task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Write every line yourself; do not copy code from anywhere.

**Goal:** A single-file Python 3.13 stdlib-only `main.py` that reads every `/input/<id>.in`, solves each 0/1 knapsack case exactly, and writes `/output/<id>.out`, fast enough to take a paid place (target: dev examples well under 840 ms, ideally ~100 ms).

**Architecture:** Read the whole file as bytes, convert all tokens to ints in one `map(int, ...)` call, then for each case filter items, take O(1) fast paths, and dispatch to the cheapest exact solver: SWAR capacity DP (packed big-int, max), SWAR value DP (packed big-int, min), or meet-in-the-middle. Packed big-int DP turns each item into ~8 C-level big-int operations, so Python's per-cell cost disappears.

**Tech Stack:** Python 3.13, stdlib only. Stage 2 uses `python3.13 -B -m unittest discover -s tests -v` because pytest is unavailable.

**Spec:** Stage 1 prompt (this run) + `../kit/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit/{competition.yaml,RULES.txt,examples/}`. NOTE: Stage 1 could not read the kit (permission denied); Task 1 Step 0 makes Stage 2 check the format below against the real examples before writing code.

## Global Constraints

- Entry: `main.py` at repo root. Python 3.13, stdlib only, no network, no dynamic import (`__import__`, `importlib`, `exec`, `eval` forbidden).
- Reads `/input/<id>.in`, writes `/output/<id>.out` (one per input file). stdin is CLOSED, stdout is NOT read — never touch `sys.stdin`; printing does nothing.
- Input: first token T; per case `N W`, then N lines `weight value`. Output: one line per case, exact optimal integer, `\n`-terminated.
- Stage 2 verified the token order and output lines against `ex1-brief` and `ex2-brief`. The kit inputs use LF-terminated lines and single spaces. The checker accepts an optional final LF and trims trailing spaces, tabs, CR, and empty lines at the end. The entry writes canonical LF-terminated answers.
- Bounds: 1 ≤ T ≤ 2,000; 0 ≤ N ≤ 20,000; ≤ 60,000 items per test; 0 ≤ W ≤ 10^18; 1 ≤ weight ≤ 10^12; 0 ≤ value ≤ 10^9.
- Every case meets ≥ 1 of (n = items with weight ≤ W): (1) n×W ≤ 2,000,000; (2) n×Σvalue ≤ 2,000,000; (3) n ≤ 30; (4) Σweight ≤ W.
- Deterministic: no wall clock, no randomness, no hash-order-dependent results.
- The kit describes ten sealed files, with whole-process wall-time caps of 1.0–1.6 s each. Qualifying entries are timed on CPU across five rounds after a warm-up, with the null-entry median deducted and the high and low samples trimmed. Task 5's seven shapes are local synthetic cases.

## File Structure

- `main.py` — the whole entry: `parse`, `solve_case`, the three solvers, `run(in_dir, out_dir)`, `main()`. Single file so no import resolution happens at start-up.
- `tests/test_solver.py` — unit tests against a brute-force/plain-DP reference defined in the test file.
- `tools/gen.py` — writes the seven hidden-test shapes to a directory (not entry code).
- `tools/bench.py` — runs `main.run` on a directory and reports CPU time via `time.process_time()` (tools may use clocks; the entry may not).

## Review Focus

1. `W = 0` or every item heavier than W → answer `0` (not a crash on empty lists). Test: `test_zero_capacity`.
2. `N = 0` cases interleaved with others (no item lines follow) → `0`, parser stays aligned. Test: `test_parse_empty_case_alignment`.
3. Value-0 items and duplicate weights/values → must not change the optimum. Test: `test_zero_values_and_duplicates`.
4. Huge W (10^18) with small n and small Σvalue → must pick value DP, never allocate W lanes. Test: `test_huge_w_value_dp`.
5. Trailing whitespace / missing final newline / CRLF in input → same answers. Test: `test_crlf_and_trailing_ws`.

---

### Task 1: Fast I/O contract and trivial fast paths

**Files:**
- Create: `main.py`, `tests/test_solver.py`

**Interfaces:**
- Produces:
  - `parse(data: bytes) -> list[tuple[int, list[int], list[int]]]` — list of `(W, ws, vs)` per case.
  - `solve_case(W: int, ws: list[int], vs: list[int]) -> int`
  - `run(in_dir: str, out_dir: str) -> None` — for every name ending `.in` in `sorted(os.listdir(in_dir))`, write `<id>.out` in `out_dir`.
  - `main() -> None` — `run("/input", "/output")`; guarded by `if __name__ == "__main__":`.

- [ ] **Step 0: Verify the format.** Open two files in the kit `examples/` and confirm: first token T, then `N W`, then N `weight value` pairs; reference `.out` has one integer per line. If anything differs, fix this plan's parse contract before continuing and note it in the commit message.

- [ ] **Step 1: Write the failing tests** (reference `ref(W, items)` = plain dict/list DP over capacity for small W, defined in the test file)

```python
def test_parse_empty_case_alignment():
    data = b"3\n0 5\n2 10\n3 4\n4 5\n1 0\n1 7\n"
    assert parse(data) == [(5, [], []), (10, [3, 4], [4, 5]), (0, [1], [7])]

def test_crlf_and_trailing_ws():
    assert parse(b"1\r\n1 5\r\n2 3   ") == [(5, [2], [3])]

def test_zero_capacity():
    assert solve_case(0, [1, 2], [5, 6]) == 0
    assert solve_case(3, [4, 9], [5, 6]) == 0
    assert solve_case(3, [], []) == 0

def test_all_fit_fast_path():
    ws = [1] * 15000; vs = list(range(15000))
    assert solve_case(10**18, ws, vs) == sum(vs)

def test_run_writes_files(tmp_path):
    i = tmp_path / "in"; o = tmp_path / "out"; i.mkdir(); o.mkdir()
    (i / "a.in").write_bytes(b"2\n2 5\n3 4\n4 5\n1 1\n2 9\n")
    run(str(i), str(o))
    assert (o / "a.out").read_text() == "5\n0\n"

def test_kit_examples():
    # for every examples/*.in in the kit, run() into tmp and compare to the
    # reference output byte-for-byte after rstrip of each line
```

- [ ] **Step 2: Run** `python3 -m pytest tests/test_solver.py -v` → FAIL (`main` has no `parse`).

- [ ] **Step 3: Implement in `main.py`.**
  - `parse`: `t = list(map(int, data.split()))` once per file (int() accepts bytes; split() eats CR/whitespace). Walk index `p`: `n, W = t[p], t[p+1]`; `ws = t[p+2:p+2+2n:2]`, `vs = t[p+3:p+2+2n:2]`; `p += 2 + 2n`. Use extended slices — no per-item Python loop.
  - `run`: `open(path, "rb").read()`; answers joined with `"\n"` plus trailing `"\n"`; one `write` per file.
  - `solve_case` fast paths in this order (each is O(n) in C):
    1. `if sum(ws) <= W: return sum(vs)` (bound 4; before filtering).
    2. Filter in one comprehension: `pairs = [(w, v) for w, v in zip(ws, vs) if w <= W and v]` (drops too-heavy and value-0 items).
    3. `n == 0 → 0`; `n == 1 → v`; recompute `sw = Σw`, `sv = Σv` on the filtered set; `sw <= W → sv`.
    4. Otherwise call `dispatch(W, pairs, sw, sv)` (Task 4). Until Task 4 exists, temporarily call `cap_dp`.

- [ ] **Step 4: Run tests** → Task-1 tests PASS (`test_kit_examples` may fail until Task 4; record which).

- [ ] **Step 5: Commit** `git add main.py tests/test_solver.py && git commit -m "feat: fast I/O, parse contract, trivial fast paths"`

---

### Task 2: SWAR capacity DP (bound 1)

**Files:** Modify `main.py`; Test `tests/test_solver.py`

**Interfaces:**
- Produces: `cap_dp(W: int, pairs: list[tuple[int, int]], sv: int) -> int` — precondition `W < Σw`, every `w ≤ W`, `v > 0`.
- Produces: `group_by_weight(W: int, pairs) -> list[tuple[int, int]]` — for each distinct weight w keep only the `W // w` largest values (sorted, deterministic).

**Algorithm (the part the signature does not determine):** dp[c] = best value with weight ≤ c, c = 0..W, packed into one int, lane width `b = sv.bit_length() + 1` (top bit of each lane is a guard), `L = W + 1` lanes.

```
REP   = ((1 << (L*b)) - 1) // ((1 << b) - 1)      # 1 in every lane
H     = REP << (b-1)                               # guard bits
FULL  = (1 << (L*b)) - 1
A = 0                                              # dp all zeros
for w, v in pairs:                                 # pairs sorted by w ascending
    B = ((A << (w*b)) + ((v * REP) << (w*b))) & FULL   # lanes c>=w: dp[c-w]+v ; lanes c<w: 0
    D = ((A | H) - B) & H                          # guard set where A >= B
    M = D - (D >> (b-1))                           # payload mask where A >= B
    A = B ^ ((A ^ B) & M)                          # lane-wise max
return A >> (W*b)                                  # top lane = dp[W]
```
Optimisation (do it): track `reach` = Σw of processed items; operate only on `Lk = min(reach, W) + 1` low lanes (dp is constant above reach). When an item raises `Lk` from `L0` to `L1`, first extend: `top = A >> ((L0-1)*b); A |= top * (REP_L1 - REP_L0)` where `REP_Lx = REP & ((1 << (Lx*b)) - 1)`; then do the item step with `REP_L1`, `H_L1`, `FULL_L1`. Answer is lane `Lk - 1` at the end.
Call `group_by_weight` first when `n > W` (the N=20,000 W=60 shape: shrinks 20,000 items to ≲ W·ln W).

- [ ] **Step 1: Failing tests**

```python
def test_cap_dp_small():
    assert cap_dp(10, [(5, 10), (4, 40), (6, 30), (3, 50)], 130) == 90

def test_cap_dp_random_vs_ref():
    rnd = random.Random(1)   # seeded, tests only
    for _ in range(300):
        n = rnd.randint(1, 25); W = rnd.randint(1, 60)
        items = [(rnd.randint(1, W), rnd.randint(1, 10**9)) for _ in range(n)]
        if sum(w for w, _ in items) <= W: continue
        assert cap_dp(W, items, sum(v for _, v in items)) == ref(W, items)

def test_group_by_weight_keeps_optimum():
    items = [(1, v) for v in range(1, 200)] + [(7, 3)] * 50
    assert cap_dp(60, group_by_weight(60, items), 10**6) == ref(60, items)
    assert len(group_by_weight(60, items)) == 60 + 8

def test_zero_values_and_duplicates():
    assert solve_case(5, [2, 2, 2, 1], [0, 3, 3, 0]) == 6
```

- [ ] **Step 2: Run** `python3 -m pytest tests/test_solver.py -k "cap_dp or group or zero_values" -v` → FAIL.
- [ ] **Step 3: Implement** `cap_dp` and `group_by_weight` per the algorithm above.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat: packed SWAR capacity DP with weight grouping`

---

### Task 3: SWAR value DP (bound 2) and meet-in-the-middle (bound 3)

**Files:** Modify `main.py`; Test `tests/test_solver.py`

**Interfaces:**
- Produces: `val_dp(W: int, pairs, sw: int, sv: int) -> int`
- Produces: `mitm(W: int, pairs) -> int`

**val_dp algorithm:** dp[j] = min weight to reach value ≥ j, j = 0..sv. "At least" semantics make lanes j < v correctly equal dp[0]+w = w, so no lane masking is needed. `INF = sw + 1`; lane width `b = (2*INF).bit_length() + 1`; L = sv + 1.

```
A = (INF * REP) & ~((1 << b) - 1)      # dp[0] = 0, others INF
for w, v in pairs:
    B = ((A << (v*b)) & FULL) + w * REP   # dp[max(0,j-v)] + w
    D = ((B | H) - A) & H                 # guard set where B >= A
    M = D - (D >> (b-1))
    A = A ^ ((A ^ B) & ~M & PAYLOAD)      # lane-wise min (PAYLOAD = H - REP); take B where B < A
    # values never exceed INF + max w < 2^(b-1): no lane overflow
Wq = min(W, sw)                          # MUST clamp: W up to 1e18 would overflow a lane
CMP = ((Wq * REP) | H) - A              # guard set where dp[j] <= Wq
return (CMP & H).bit_count() - 1        # dp is non-decreasing in j ⇒ count of feasible lanes - 1
```
(Implementer may reorder the min formula; the test decides.)

**mitm algorithm:** split pairs into halves (first `n//2`, rest). For each half build subset sums with list-doubling: `sw_ = sw_ + [x + w for x in sw_]` (same for values). Half B: sort indices by weight, build weights list `Bw` and running-max values `Bbest`. For half A: `idx = map(bisect_right, repeat(Bw), (W - a for a in Aw))`; answer `max(av + Bbest[i-1] for av, i in zip(Av, idx) if i)` — `i == 0` exactly when `a > W`, so the `if i` skips infeasible A-subsets. n ≤ 30 ⇒ ≤ 32,768 subsets per half.

- [ ] **Step 1: Failing tests**

```python
def test_val_dp_random_vs_ref():
    rnd = random.Random(2)
    for _ in range(300):
        n = rnd.randint(1, 25); W = rnd.randint(1, 60)
        items = [(rnd.randint(1, W), rnd.randint(1, 4)) for _ in range(n)]
        sw = sum(w for w, _ in items)
        if sw <= W: continue
        assert val_dp(W, items, sw, sum(v for _, v in items)) == ref(W, items)

def test_huge_w_value_dp():
    items = [(10**12 - i, 1 + i % 4) for i in range(500)]
    W = 10**18 // 4000   # ≈ 250 items fit of 500
    assert solve_case(W, *map(list, zip(*items))) == ref_value(W, items)  # ref_value = plain list DP over values

def test_mitm_random_vs_bruteforce():
    rnd = random.Random(3)
    for n in (1, 2, 5, 12, 18):
        items = [(rnd.randint(1, 10**12), rnd.randint(0, 10**9)) for _ in range(n)]
        W = sum(w for w, _ in items) // 2
        items = [(w, v) for w, v in items if w <= W]
        assert mitm(W, items) == brute(W, items)   # brute = itertools.product over 2^n

def test_mitm_n30_speed_sanity():
    rnd = random.Random(4)
    items = [(rnd.randint(10**11, 10**12), rnd.randint(1, 10**9)) for _ in range(30)]
    mitm(sum(w for w, _ in items) // 2, items)     # must finish; bench in Task 5
```

- [ ] **Step 2: Run** `python3 -m pytest tests/test_solver.py -k "val_dp or mitm or huge_w" -v` → FAIL.
- [ ] **Step 3: Implement** `val_dp` and `mitm`.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat: SWAR value DP and meet-in-the-middle`

---

### Task 4: Dispatch

**Files:** Modify `main.py`; Test `tests/test_solver.py`

**Interfaces:**
- Consumes: `cap_dp`, `group_by_weight`, `val_dp`, `mitm`.
- Produces: `dispatch(W: int, pairs, sw: int, sv: int) -> int`; `solve_case` calls it after fast paths.

**Rule** (costs in "big-int words touched + per-item overhead"; constants are initial values, Task 5 tunes them):
```
n = len(pairs); Wc = min(W, sw)
if n > Wc: pairs = group_by_weight(Wc, pairs); n = len(pairs)   # only when Wc small enough to be a DP candidate
cost_cap = n * (40 + Wc * sv.bit_length() // 64)   if n * Wc  <= 50_000_000 else INF
cost_val = n * (40 + sv * sw.bit_length() // 64)   if n * sv  <= 50_000_000 else INF
cost_mm  = 3 * 2 ** ((n + 1) // 2)                  if n <= 34 else INF
pick argmin; ties → cap, val, mm (fixed order ⇒ deterministic)
```
At least one is finite by the spec's guarantee; if none is (invalid input), fall back to `mitm` when n ≤ 40 else `val_dp`.

- [ ] **Step 1: Failing tests**

```python
def test_solve_case_random_all_shapes():
    rnd = random.Random(5)
    for _ in range(500):
        n = rnd.randint(0, 22); W = rnd.choice([0, 1, 7, 50, 10**6, 10**18])
        ws = [rnd.choice([rnd.randint(1, 60), rnd.randint(1, 10**12)]) for _ in range(n)]
        vs = [rnd.randint(0, rnd.choice([4, 10**9])) for _ in range(n)]
        assert solve_case(W, ws, vs) == brute(W, list(zip(ws, vs)))

def test_dispatch_picks_value_dp_for_huge_w(monkeypatch):
    # monkeypatch cap_dp to raise; a value-DP-shaped case must still solve
```

- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** `dispatch`. **Step 4: Run full suite incl. `test_kit_examples`** → all PASS.
- [ ] **Step 5: Commit** `feat: cost-based solver dispatch`

---

### Task 5: Shape generator, benchmark, tuning

**Files:** Create `tools/gen.py`, `tools/bench.py`

**Interfaces:**
- `tools/gen.py OUT_DIR` writes `s1.in … s7.in` (seeded `random.Random(42)`):
  s1 1,500 tiny cases (n 0–8, W ≤ 50); s2 3 cases × 15,000 items all fitting; s3 N=20,000 W=4,000 with 250 items ≤ W (rest weight > W); s4 N=20,000 W=60; s5 N=150 W=8,000 values ≤ 10^9; s6 2 cases N=500 values 1–4, weights ~10^12, W ≈ half Σw; s7 3 cases N=26/28/30 weights/values ~10^12/10^9.
  Ensure each case satisfies one of the four bounds (assert in the generator).
- `tools/bench.py IN_DIR` — `python3 -I tools/bench.py DIR`: imports `main`, runs `main.run(DIR, tmp)` 5×, prints median `process_time` per file and total.

- [ ] **Step 1:** Generate shapes; cross-check `main.run` output on s1, s5, s6, s7 against the test-file reference solvers (write a `tests/test_shapes.py::test_shapes_match_reference`, marked slow).
- [ ] **Step 2:** Bench. Pass criteria on this laptop (grader is 4–5× slower, caps ≥ 1.0 s): every shape file ≤ 150 ms; kit `examples/` total ≤ 100 ms compute (target), hard ceiling 400 ms.
- [ ] **Step 3:** If any shape exceeds its budget, tune only dispatch constants / grouping threshold, re-run full tests. Record before/after numbers verbatim from bench output in `work/bench.md` — no estimated numbers.
- [ ] **Step 4:** Final checks: `grep -nE "import (random|time|importlib)|__import__|exec\(|eval\(|stdin|print\(" main.py` → no hits. Entry is only ever exercised via `run(tmp_in, tmp_out)` locally; `main()` hard-codes `/input` and `/output`.
- [ ] **Step 5: Commit** `chore: shape generator, benchmark, tuned dispatch`
