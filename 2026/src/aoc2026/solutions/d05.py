import math
from collections import deque
from dataclasses import dataclass
from io import TextIOWrapper
from typing import Literal

from ..lib import advent


@dataclass
class Button:
    type: Literal['cat', 'mul', 'div', 'swp', 'oct', 'bksp']
    primary: int = 0
    secondary: int = 0


@advent.parser(5)
def parse(file: TextIOWrapper):
    buttons: list[Button] = []
    for token in file.read().strip().split(' '):
        if token.startswith('[*'):
            buttons.append(Button('mul', int(token[2:-1])))
        elif token.startswith('[/'):
            buttons.append(Button('div', int(token[2:-1])))
        elif token == '[oct]':
            buttons.append(Button('oct'))
        elif token == '[bksp]':
            buttons.append(Button('bksp'))
        elif '->' in token:
            a, b = map(int, token[1:-1].split('->'))
            buttons.append(Button('swp', a, b))
        else:
            buttons.append(Button('cat', int(token[1:-1])))
    return buttons


@advent.solver(5, part=1)
def solve1(buttons: list[Button]):
    q: deque[tuple[int, int]] = deque()
    seen: set[int] = set()
    q.append((0, 0))

    while q:
        value, depth = q.popleft()
        seen.add(value)
        if depth == 3:
            continue

        for button in buttons:
            button_value = press(button, value)
            q.appendleft((button_value, depth + 1))

    return sum(seen)


@advent.solver(5, part=2, reparse=False)
def solve2(buttons: list[Button]):
    q = deque()
    seen = set()
    q.append(0)

    while q:
        value = q.popleft()
        seen.add(value)

        for button in buttons:
            button_value = press(button, value)
            if button_value > 9999 or button_value in seen:
                continue
            q.appendleft(button_value)

    return sum(seen)


def press(button: Button, value: int) -> int:
    match button.type:
        case 'cat':
            value *= 10
            value += button.primary
        case 'mul':
            value *= button.primary
        case 'div':
            value //= button.primary
        case 'swp':
            value = swap_digits(button.primary, button.secondary, value)
        case 'oct':
            value = int(oct(value)[2:])
        case 'bksp':
            value //= 10
    return value


def swap_digits(src: int, dst: int, value: int) -> int:
    new = 0
    pow10 = 10 ** (int(math.log10(value or 1)))
    while pow10 > 0:
        digit = (value % (pow10 * 10)) - (value % (pow10))
        if digit == (src * pow10):
            new += dst * (pow10)
        else:
            new += digit
        pow10 //= 10
    return new
