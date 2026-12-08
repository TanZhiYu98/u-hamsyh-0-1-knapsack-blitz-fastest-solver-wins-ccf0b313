from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from main import parse, run
from test_solver import brute_force, capacity_reference, value_reference
from tools.gen import generate


def subset_reference(capacity, items):
    def visit(half, index, weight, value):
        if index == len(half):
            yield weight, value
            return
        extra_weight, extra_value = half[index]
        yield from visit(half, index + 1, weight, value)
        if weight + extra_weight <= capacity:
            yield from visit(half, index + 1, weight + extra_weight, value + extra_value)

    left = sorted(visit(items[::2], 0, 0, 0), reverse=True)
    right = iter(sorted(visit(items[1::2], 0, 0, 0)))
    candidate = next(right, None)
    best_right = best = 0
    for weight, value in left:
        while candidate is not None and weight + candidate[0] <= capacity:
            best_right = max(best_right, candidate[1])
            candidate = next(right, None)
        best = max(best, value + best_right)
    return best


def all_fit_reference(capacity, items):
    usable = [(weight, value) for weight, value in items if weight <= capacity]
    assert sum(weight for weight, _ in usable) <= capacity
    return sum(value for _, value in usable)


class ShapeTests(TestCase):
    def test_shapes_match_reference(self):
        """Slow integration check of all seven generated files."""
        references = (brute_force, all_fit_reference, capacity_reference,
                      capacity_reference, capacity_reference, value_reference, subset_reference)
        with TemporaryDirectory(dir=Path.cwd()) as directory:
            source, target = Path(directory) / "input", Path(directory) / "output"
            generate(source)
            target.mkdir()
            run(source, target)
            for index, reference in enumerate(references, start=1):
                with self.subTest(shape=index):
                    cases = parse((source / f"s{index}.in").read_bytes())
                    expected = [reference(room, list(zip(weights, values))) for room, weights, values in cases]
                    actual = (target / f"s{index}.out").read_text().splitlines()
                    self.assertEqual(actual, [str(value) for value in expected])
