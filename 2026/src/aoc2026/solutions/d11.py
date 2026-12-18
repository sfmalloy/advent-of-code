import re
from dataclasses import dataclass
from io import TextIOWrapper
from typing import Literal

from ..lib import advent


@dataclass
class Expression:
    op: Literal['add', 'sub']
    c: int
    pivot: int | None = None
    comparator: Literal['lt', 'gt'] | None = None

    def apply(self, num: int | float) -> int | float:
        if self.comparator:
            assert self.pivot
            if self.comparator == 'lt' and num >= self.pivot:
                return num
            elif self.comparator == 'gt' and num <= self.pivot:
                return num
        if self.op == 'sub':
            return self.c - num
        return self.c + num


@dataclass(frozen=True, eq=True)
class Range:
    min: float = -float('inf')
    max: float = float('inf')


@advent.parser(11)
def parse(file: TextIOWrapper):
    lines = []
    for line in file:
        op = 'add' if '+' in line else 'sub'
        nums = re.findall(r'-?[0-9]+', line)
        assert nums and len(nums) > 0
        expr = Expression(op=op, c=int(nums[0]))
        if '>' in line:
            assert len(nums) > 1
            expr.comparator = 'gt'
            expr.pivot = int(nums[1])
        elif '<' in line:
            expr.comparator = 'lt'
            expr.pivot = int(nums[1])
        lines.append(expr)
    return lines


@advent.solver(11, part=1)
def solve1(lines: list[Expression]):
    acc = 2026
    for line in lines:
        acc = line.apply(acc)
    return acc


@advent.solver(11, part=2)
def solve2(lines: list[Expression]):
    return walk(Range(), lines, {})


def walk(rng: Range, lines: list[Expression], cache: dict[Range, int], i: int = 0):
    rng = Range(min(rng.min, rng.max), max(rng.min, rng.max))
    if rng in cache:
        return cache[rng]
    if i == len(lines):
        cache[rng] = 1 if rng.min <= 2026 <= rng.max else 0
        return cache[rng]

    line = lines[i]
    if not line.comparator:
        return walk(Range(line.apply(rng.min), line.apply(rng.max)), lines, cache, i + 1)

    if rng.min > rng.max:
        return 0

    assert line.pivot
    result = 0
    if line.comparator == 'lt':
        if rng.min < line.pivot:
            if rng.max >= line.pivot:
                a = walk(Range(line.apply(rng.min), line.apply(line.pivot - 1)), lines, cache, i + 1)
                b = walk(Range(line.pivot, rng.max), lines, cache, i + 1)
                result = a + b
            else:
                result = walk(Range(line.apply(rng.min), line.apply(rng.max)), lines, cache, i + 1)
        elif rng.min >= line.pivot:
            result = walk(Range(rng.min, rng.max), lines, cache, i + 1)
    else:
        if rng.max <= line.pivot:
            result = walk(Range(rng.min, rng.max), lines, cache, i + 1)
        elif rng.max > line.pivot:
            if rng.min <= line.pivot:
                a = walk(Range(rng.min, line.pivot), lines, cache, i + 1)
                b = walk(Range(line.apply(line.pivot + 1), line.apply(rng.max)), lines, cache, i + 1)
                result = a + b
            else:
                result = walk(Range(line.apply(rng.min), line.apply(rng.max)), lines, cache, i + 1)
    cache[rng] = result
    return result
