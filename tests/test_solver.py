from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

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


def value_reference(limit, items):
    unreachable = limit + 1
    lightest = [0] + [unreachable] * sum(value for _, value in items)
    reach = 0
    for weight, value in items:
        reach += value
        for score in range(reach, value - 1, -1):
            lightest[score] = min(lightest[score], lightest[score - value] + weight)
    return max(score for score, weight in enumerate(lightest) if weight <= limit)


def brute_force(limit, items):
    usable = [(weight, value) for weight, value in items if weight <= limit]
    if sum(weight for weight, _ in usable) <= limit:
        return sum(value for _, value in usable)

    def search(index, room):
        if index == len(usable):
            return 0
        weight, value = usable[index]
        best = search(index + 1, room)
        if weight <= room:
            best = max(best, value + search(index + 1, room - weight))
        return best

    return search(0, limit)


def large_capacity_items():
    return [(10**12 - index, 1 + index % 4) for index in range(500)]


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


class ValueAndSubsetTests(TestCase):
    def test_value_random_vs_reference(self):
        rng = Random(2)
        for _ in range(300):
            room = rng.randint(1, 60)
            items = [(rng.randint(1, room), rng.randint(1, 4))
                     for _ in range(rng.randint(1, 25))]
            weights, values = map(sum, zip(*items))
            self.assertEqual(main.val_dp(room, items, weights, values), capacity_reference(room, items))

    def test_large_capacity_value_dp(self):
        room = 10**18 // 4_000
        items = large_capacity_items()
        weights, values = map(sum, zip(*items))
        self.assertEqual(main.val_dp(room, items, weights, values), value_reference(room, items))
        self.assertEqual(main.val_dp(10**18, [(7, 5)], 7, 5), 5)

    def test_mitm_random_vs_brute_force(self):
        rng = Random(3)
        for count in [*range(15)] * 3 + [18]:
            items = [(rng.randint(1, 10**12), rng.randint(0, 10**9)) for _ in range(count)]
            room = sum(weight for weight, _ in items) // 2
            self.assertEqual(main.mitm(room, items), brute_force(room, items))

    def test_mitm_thirty_items_exact_fit(self):
        items = [(10**12, 10**9 - index) for index in range(30)]
        self.assertEqual(main.mitm(13 * 10**12, items), sum(value for _, value in items[:13]))


class DispatchTests(TestCase):
    def test_solve_random_all_shapes(self):
        rng = Random(5)
        for _ in range(500):
            count = rng.randint(0, 22)
            room = rng.choice([0, 1, 7, 50, 10**6, 10**18])
            items = [(rng.choice([rng.randint(1, 60), rng.randint(1, 10**12)]),
                      rng.randint(0, rng.choice([4, 10**9]))) for _ in range(count)]
            weights = [weight for weight, _ in items]
            values = [value for _, value in items]
            self.assertEqual(main.solve_case(room, weights, values), brute_force(room, items))

    def test_dispatch_uses_value_lanes_for_large_capacity(self):
        room = 10**18 // 4_000
        items = large_capacity_items()
        weights, values = map(list, zip(*items))
        with patch.object(main, "cap_dp", side_effect=AssertionError("capacity DP selected")):
            self.assertEqual(main.solve_case(room, weights, values), value_reference(room, items))

    def test_dispatch_uses_subsets_for_large_weights_and_values(self):
        weights = [10**12] * 8
        values = [10**9 - index for index in range(8)]
        self.assertEqual(main.solve_case(3 * 10**12, weights, values), sum(values[:3]))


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
