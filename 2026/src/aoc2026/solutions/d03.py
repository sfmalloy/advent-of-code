from io import TextIOWrapper
from itertools import combinations

from ..lib import advent
from ..lib.common.vec import Vec2


@advent.parser(3)
def parse(file: TextIOWrapper) -> list[list[bool]]:
    return [[c == '#' for c in line.strip()] for line in file]


@advent.solver(3, part=1)
def solve1(grid: list[list[bool]]) -> int:
    squares = 0
    for r, row in enumerate(grid):
        for c, col in enumerate(row):
            if not col:
                continue
            for delta in range(1, min(len(row) - r, len(grid) - c)):
                top_left = grid[r][c]
                top_right = grid[r + delta][c]
                bottom_left = grid[r][c + delta]
                bottom_right = grid[r + delta][c + delta]
                if top_left and top_right and bottom_left and bottom_right:
                    squares += 1
    return squares


@advent.solver(3, part=2)
def solve2(grid: list[list[bool]]) -> int:
    points: set[Vec2] = set()
    for r, row in enumerate(grid):
        for c, col in enumerate(row):
            if col:
                points.add(Vec2(r, c))

    seen = set()
    for a, b in combinations(points, 2):
        slope = b - a

        slope = Vec2(-slope.y, slope.x)
        c = b + slope
        if c not in points:
            continue

        slope = Vec2(-slope.y, slope.x)
        d = c + slope
        if d not in points:
            continue

        seen.add(tuple(sorted([a, b, c, d])))
    return len(seen)
