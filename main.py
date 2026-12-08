import os
from bisect import bisect_right
from itertools import repeat


NO_COST = float("inf")
MAX_DP_CELLS = 50_000_000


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


def group_by_weight(capacity: int, items: list[tuple[int, int]]) -> list[tuple[int, int]]:
    buckets = {}
    for weight, value in items:
        buckets.setdefault(weight, []).append(value)
    return [(weight, value) for weight in sorted(buckets)
            for value in sorted(buckets[weight], reverse=True)[:capacity // weight]]


def cap_dp(capacity: int, items: list[tuple[int, int]], total_value: int) -> int:
    width = total_value.bit_length() + 1
    guard_shift = width - 1
    lane_mask = (1 << width) - 1
    full_mask = lane_mask
    ones = 1
    guards = 1 << guard_shift
    packed = 0
    reach = 0
    for weight, value in sorted(items):
        if reach < capacity:
            new_reach = min(reach + weight, capacity)
            full_mask = (1 << ((new_reach + 1) * width)) - 1
            new_ones = full_mask // lane_mask
            # Above the old reach, the best value was the old top lane.
            packed |= (packed >> (reach * width)) * (new_ones - ones)
            ones = new_ones
            guards = ones << guard_shift
            reach = new_reach

        included = ((packed + value * ones) << (weight * width)) & full_mask
        # A guard survives subtraction exactly where skipping is at least as good.
        keep = ((packed | guards) - included) & guards
        select = keep - (keep >> guard_shift)
        packed = included ^ ((included ^ packed) & select)
    return packed >> (reach * width)


def val_dp(capacity: int, items: list[tuple[int, int]], total_weight: int, total_value: int) -> int:
    unreachable = total_weight + 1
    guard_shift = (unreachable * 2).bit_length()
    width = guard_shift + 1
    lane_mask = (1 << width) - 1
    full_mask = (1 << ((total_value + 1) * width)) - 1
    ones = full_mask // lane_mask
    guards = ones << guard_shift
    packed = unreachable * (ones - 1)

    for weight, value in items:
        # Lane j tracks the weight to reach at least j. A shift fills lanes below v
        # with zero, so taking this item in those lanes costs just its weight.
        included = ((packed << (value * width)) & full_mask) + weight * ones
        keep = ((included | guards) - packed) & guards
        select = keep - (keep >> guard_shift)
        packed = included ^ ((included ^ packed) & select)

    limit = min(capacity, total_weight) * ones
    feasible = ((limit | guards) - packed) & guards
    return feasible.bit_count() - 1


def subset_totals(items: list[tuple[int, int]]) -> tuple[list[int], list[int]]:
    weights, values = [0], [0]
    for weight, value in items:
        weights += [previous + weight for previous in weights]
        values += [previous + value for previous in values]
    return weights, values


def mitm(capacity: int, items: list[tuple[int, int]]) -> int:
    middle = len(items) // 2
    left_weights, left_values = subset_totals(items[:middle])
    right_weights, right_values = subset_totals(items[middle:])

    by_weight = sorted(range(len(right_weights)), key=right_weights.__getitem__)
    frontier_weights, frontier_values = [], []
    best = -1
    for index in by_weight:
        value = right_values[index]
        if value > best:
            best = value
            frontier_weights.append(right_weights[index])
            frontier_values.append(value)

    positions = map(bisect_right, repeat(frontier_weights), (capacity - weight for weight in left_weights))
    return max(value + frontier_values[position - 1]
               for value, position in zip(left_values, positions) if position)


def dispatch(capacity: int, items: list[tuple[int, int]], total_weight: int, total_value: int) -> int:
    capacity = min(capacity, total_weight)
    if len(items) > capacity:
        items = group_by_weight(capacity, items)
    count = len(items)

    capacity_cost = value_cost = subset_cost = NO_COST
    if count * capacity <= MAX_DP_CELLS:
        capacity_cost = count * (40 + capacity * total_value.bit_length() // 64)
    if count * total_value <= MAX_DP_CELLS:
        value_cost = count * (40 + total_value * total_weight.bit_length() // 64)
    if count <= 34:
        subset_cost = 3 << ((count + 1) // 2)

    if capacity_cost == value_cost == subset_cost == NO_COST:
        # Valid cases always admit at least one of the three estimates above.
        if count <= 40:
            return mitm(capacity, items)
        return val_dp(capacity, items, total_weight, total_value)
    if capacity_cost <= min(value_cost, subset_cost):
        return cap_dp(capacity, items, total_value)
    if value_cost <= subset_cost:
        return val_dp(capacity, items, total_weight, total_value)
    return mitm(capacity, items)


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
    return dispatch(capacity, items, total_weight, total_value)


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
