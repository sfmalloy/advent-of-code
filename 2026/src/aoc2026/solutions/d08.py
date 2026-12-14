import math
from io import TextIOWrapper

from ..lib import advent


@advent.parser(8)
def parse(file: TextIOWrapper) -> tuple[str, int, int]:
    seed, start, length = file.read().strip().splitlines()
    return seed.split(': ')[1], int(start.split(': ')[1]), int(length.split(': ')[1])


@advent.solver(8, part=1)
def solve1(seed: str, start: int, length: int) -> str:
    return word(seed, start, length)


@advent.solver(8, part=2, reparse=False)
def solve2(seed: str, start: int, length: int):
    return word(seed, start + 100000000000000, length)


def word(seed: str, start: int, length: int):
    start -= 1  # haha, off-by-one go brrr
    indices = []
    for index in range(start, start + length):
        while index >= len(seed):
            index = back_index(index, len(seed))
        indices.append(index)
    return ''.join([seed[x] for x in indices])


def back_index(t: int, seed: int) -> int:
    # I could simplify this a bit but this is how I wrote it out
    # on paper so I'm leaving it like this
    base = math.floor((-1 + math.sqrt(1 + 8 * t - 8 * seed)) / 2)
    dbl = 2 * base
    c = ((base * (base + 1)) // 2) + seed
    delta = t - c
    return dbl - delta
