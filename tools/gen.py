from pathlib import Path
from random import Random
import sys


def write_batch(path, cases):
    assert 1 <= len(cases) <= 2_000
    assert sum(len(items) for _, items in cases) <= 60_000
    lines = [str(len(cases))]
    for capacity, items in cases:
        assert 0 <= capacity <= 10**18 and len(items) <= 20_000
        assert all(1 <= weight <= 10**12 and 0 <= value <= 10**9 for weight, value in items)
        usable = [(weight, value) for weight, value in items if weight <= capacity]
        count = len(usable)
        assert (count * capacity <= 2_000_000
                or count * sum(value for _, value in usable) <= 2_000_000
                or count <= 30
                or sum(weight for weight, _ in usable) <= capacity)
        lines.append(f"{len(items)} {capacity}")
        lines.extend(f"{weight} {value}" for weight, value in items)
    path.write_bytes(("\n".join(lines) + "\n").encode("ascii"))


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    rng = Random(42)

    def items(count, min_weight, max_weight, min_value=0, max_value=10**9):
        return [(rng.randint(min_weight, max_weight), rng.randint(min_value, max_value))
                for _ in range(count)]

    tiny = [(rng.randint(0, 50), items(rng.randint(0, 8), 1, 40, max_value=100))
            for _ in range(1_500)]
    write_batch(directory / "s1.in", tiny)

    exact_fit = items(15_000, 1, 10**12)
    filtered_fit = items(10_000, 1, 90_000_000) + items(5_000, 900_000_000_001, 10**12)
    rng.shuffle(filtered_fit)
    write_batch(directory / "s2.in", [(sum(weight for weight, _ in exact_fit), exact_fit),
                                     (10**18, items(15_000, 1, 10**12)),
                                     (900_000_000_000, filtered_fit)])

    mostly_heavy = items(250, 1, 4_000) + items(19_750, 4_001, 10**12)
    rng.shuffle(mostly_heavy)
    write_batch(directory / "s3.in", [(4_000, mostly_heavy)])
    write_batch(directory / "s4.in", [(60, items(20_000, 1, 60))])

    weights = [rng.randint(1, 4_000) for _ in range(150)]
    write_batch(directory / "s5.in", [(8_000, [(weight, weight + 800 + rng.randint(-5, 5))
                                               for weight in weights])])

    small_values = []
    for _ in range(2):
        batch = items(500, 10**9, 10**12, 1, 4)
        small_values.append((3 * sum(weight for weight, _ in batch) // 10, batch))
    write_batch(directory / "s6.in", small_values)

    few_items = []
    for count, percent in [(26, 40), (28, 50), (30, 60)]:
        batch = items(count, 10**11, 10**12, 10**8, 10**9)
        if count == 30:
            batch = [(weight, weight // 1_000) for weight, _ in batch]
        few_items.append((percent * sum(weight for weight, _ in batch) // 100, batch))
    write_batch(directory / "s7.in", few_items)


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
