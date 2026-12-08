from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest import TestCase

import main


KIT = (Path(__file__).resolve().parents[2] / "kit"
       / "u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-kit"
       / "examples")


def capacity_reference(limit, items):
    best = [0] * (limit + 1)
    for weight, value in items:
        for room in range(limit, weight - 1, -1):
            best[room] = max(best[room], best[room - weight] + value)
    return best[-1]


class CapacityTests(TestCase):
    def test_capacity_exact_fit_and_lane_growth(self):
        items = [(7, 25), (3, 14), (6, 20), (5, 17)]
        self.assertEqual(main.cap_dp(10, items, 76), 39)
        self.assertEqual(main.cap_dp(60, [(2, 11), (7, 3)], 14), 14)

    def test_capacity_random_vs_reference(self):
        rng = Random(1)
        for _ in range(300):
            room = rng.randrange(1, 61)
            items = [(rng.randint(1, room), rng.randint(1, 10**9))
                     for _ in range(rng.randint(1, 25))]
            self.assertEqual(main.cap_dp(room, items, sum(value for _, value in items)),
                             capacity_reference(room, items))

    def test_group_by_weight_keeps_optimum(self):
        items = [(1, value) for value in range(50, 250)] + [(7, 3)] * 50
        grouped = main.group_by_weight(60, items)
        self.assertEqual(len(grouped), 68)
        self.assertEqual(main.cap_dp(60, grouped, sum(value for _, value in grouped)),
                         capacity_reference(60, items))

    def test_zero_values_and_duplicates(self):
        self.assertEqual(main.solve_case(5, [2, 2, 2, 2, 1], [0, 3, 3, 3, 0]), 6)


class EntryTests(TestCase):
    def test_parse_empty_case_alignment(self):
        batch = b"3\n0 12\n1 9\n3 7\n0 0\n"
        self.assertEqual(main.parse(batch), [(12, [], []), (9, [3], [7]), (0, [], [])])

    def test_crlf_and_trailing_ws(self):
        self.assertEqual(main.parse(b"1\r\n2 8\r\n1 4\r\n7 6\t "), [(8, [1, 7], [4, 6])])

    def test_zero_capacity(self):
        for room, weights, values in [(0, [1, 2], [5, 6]), (2, [3, 4], [6, 9]), (5, [], [])]:
            self.assertEqual(main.solve_case(room, weights, values), 0)

    def test_all_fit_fast_path(self):
        values = list(range(15_000))
        self.assertEqual(main.solve_case(10**18, [1] * len(values), values), sum(values))
        self.assertEqual(main.solve_case(6, [2, 3, 7, 5], [4, 9, 100, 0]), 13)

    def test_run_writes_files(self):
        with TemporaryDirectory(dir=Path.cwd()) as directory:
            root = Path(directory)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            target.mkdir()
            (source / "first.in").write_bytes(b"2\n2 6\n3 7\n4 10\n1 4\n5 12\n")
            (source / "second.in").write_bytes(b"1\n2 5\n2 4\n3 9\n")
            (source / "ignore.txt").touch()
            main.run(source, target)
            self.assertEqual({file.name: file.read_bytes() for file in target.iterdir()},
                             {"first.out": b"10\n0\n", "second.out": b"13\n"})

    def test_kit_examples(self):
        source = KIT / "input"
        inputs = sorted(source.glob("*.in"))
        self.assertEqual(len(inputs), 4)
        with TemporaryDirectory(dir=Path.cwd()) as directory:
            main.run(source, directory)
            for file in inputs:
                with self.subTest(file=file.name):
                    name = file.with_suffix(".out").name
                    expected = (KIT / "reference" / name).read_bytes()
                    self.assertEqual((Path(directory) / name).read_bytes(), expected)
