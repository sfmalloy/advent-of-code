from collections import Counter
from io import TextIOWrapper

from ..lib import advent


@advent.parser(1)
def parse(file: TextIOWrapper) -> list[int]:
    return [int(line.strip()) for line in file]


@advent.solver(1, part=1)
def solve1(ids: list[int]) -> int:
    counts: Counter[int] = Counter()
    for id in ids:
        counts[id] += 1
    big = sorted(counts.items(), key=lambda p: p[1], reverse=True)
    return big[0][0] * big[1][0] * big[2][0]


@advent.solver(1, part=2)
def solve2(ids: list[int]) -> int:
    counts: Counter[int] = Counter()
    for id in ids:
        counts[id] += 1
    big = sorted(counts.items(), key=lambda p: p[1])
    return big[0][0] * big[1][0] * big[2][0]
