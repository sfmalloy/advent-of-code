from collections import deque
from io import TextIOWrapper

from ..lib import advent


@advent.parser(8)
def parse(file: TextIOWrapper) -> tuple[str, int, int]:
    seed, start, length = file.read().strip().splitlines()
    return seed.split(': ')[1], int(start.split(': ')[1]), int(length.split(': ')[1])


@advent.solver(8, part=1)
def solve1(seed: str, start: int, length: int):
    q = deque(c for c in seed)
    i = 0
    curr_length = len(seed)
    while curr_length < start + length:
        for k in range(i, -1, -1):
            q.append(q[k])
        q.popleft()
        i += 1
        curr_length += i

    return ''.join(q[c % len(q)] for c in range(start - i - 1, start + length - i - 1))


@advent.solver(8, part=2)
def solve2(seed: str, start: int, length: int):
    pass
