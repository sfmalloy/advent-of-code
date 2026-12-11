import math
from collections import deque
from io import TextIOWrapper

from ..lib import advent


@advent.parser(8)
def parse(file: TextIOWrapper) -> tuple[str, int, int]:
    seed, start, length = file.read().strip().splitlines()
    return seed.split(': ')[1], int(start.split(': ')[1]), int(length.split(': ')[1])


@advent.solver(8, part=1)
def solve1(seed: str, start: int, length: int) -> str:
    return word(seed, start, length)


@advent.solver(8, part=2)
def solve2(seed: str, start: int, length: int):
    return word(seed, start + 100000000000000, length)


def word(seed: str, start: int, length: int):
    start -= 1  # haha, off-by-one go brrr
    indices = [index(t, len(seed)) for t in range(start, start + length)]

    q = deque(c for c in seed)
    i = 0
    curr_length = len(seed)
    big = [s for s in seed]
    while len(big) <= max(indices):
        for k in range(i, -1, -1):
            big.append(q[k])
            q.append(q[k])
        q.popleft()
        i += 1
        curr_length += i

    return ''.join([big[x] for x in indices])


def index(t: int, seed: int) -> int:
    # I could simplify this a bit but this is how I wrote it out
    # on paper so I'm leaving it like this
    base = math.floor((-1 + math.sqrt(1 + 8 * t - 8 * seed)) / 2)
    dbl = 2 * base
    c = ((base * (base + 1)) // 2) + seed
    delta = t - c
    return dbl - delta
