import os


def parse(data: bytes) -> list[tuple[int, list[int], list[int]]]:
    numbers = list(map(int, data.split()))
    cases = []
    header = 1
    for _ in range(numbers[0]):
        count, capacity = numbers[header:header + 2]
        start = header + 2
        header = start + 2 * count
        cases.append((capacity, numbers[start:header:2], numbers[start + 1:header:2]))
    return cases


def solve_case(capacity: int, weights: list[int], values: list[int]) -> int:
    if sum(weights) <= capacity:
        return sum(values)

    items = [(weight, value) for weight, value in zip(weights, values)
             if weight <= capacity and value]
    if len(items) <= 1:
        return items[0][1] if items else 0

    total_weight = sum(weight for weight, _ in items)
    total_value = sum(value for _, value in items)
    if total_weight <= capacity:
        return total_value
    if capacity * len(items) > 2_000_000:
        raise NotImplementedError("capacity DP cannot yet handle this case")
    best = [0] * (capacity + 1)
    for weight, value in items:
        for room in range(capacity, weight - 1, -1):
            best[room] = max(best[room], best[room - weight] + value)
    return best[-1]


def run(in_dir: str, out_dir: str) -> None:
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "rb") as source:
            cases = parse(source.read())
        answers = [str(solve_case(*case)) for case in cases]
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as target:
            target.write(("\n".join(answers) + "\n").encode("ascii"))


def main() -> None:
    run("/input", "/output")


if __name__ == "__main__":
    main()
