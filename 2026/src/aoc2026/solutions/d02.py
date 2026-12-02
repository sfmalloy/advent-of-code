from io import TextIOWrapper

from ..lib import advent

KEY = {
    'r': 0,
    'o': 1,
    'y': 2,
    'g': 3,
    'b': 4,
    'v': 5
}

MAX_DIST = 6


@advent.parser(2)
def parse(file: TextIOWrapper):
    return [KEY[c] for c in file.read().strip()]


@advent.solver(2, part=1)
def solve1(instructions: list[int]):
    curr = KEY['r']
    pos = 0
    for c in instructions:
        if c == curr:
            pos += 6
        else:
            pos += (c - curr) % MAX_DIST
        curr = c
    return pos

@advent.solver(2, part=2)
def solve2(instructions: list[int]):
    counts = [0 for _ in range(MAX_DIST)]
    for c in instructions:
        counts[c] += 1

    curr = KEY['r']
    dist = 0
    for _ in range(len(instructions)):
        d = 6
        next = (curr + d) % MAX_DIST
        while counts[next] == 0:
            d -= 1
            next = (curr + d) % MAX_DIST
        counts[next] -= 1
        dist += d
        curr = next
    return dist
