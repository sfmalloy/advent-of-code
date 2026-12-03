from collections import Counter
from io import TextIOWrapper

from ..lib import advent


@advent.parser(1)
def parse(file: TextIOWrapper) -> list[int]:
    return [int(line.strip()) for line in file]


@advent.solver(1)
def solve(ids: list[int]) -> tuple[int, int]:
    counts: Counter[int] = Counter()
    for id in ids:
        counts[id] += 1
    ordered = sorted(counts.items(), key=lambda p: p[1])
    part1 = ordered[-1][0] * ordered[-2][0] * ordered[-3][0]
    part2 = ordered[0][0] * ordered[1][0] * ordered[2][0]
    return part1, part2
