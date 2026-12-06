"""
Common helper functions and classes used in puzzle solutions
"""

import math


def magnitude(num: int) -> int:
    if num == 0:
        return 1
    return int(math.log10(num) + 1)


def intlist(string: str, delim=None) -> list[int]:
    return list(map(int, string.split(delim)))
