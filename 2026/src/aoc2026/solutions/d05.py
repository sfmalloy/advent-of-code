from dataclasses import dataclass
from io import TextIOWrapper
from sys import setrecursionlimit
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
    return sum(search1(buttons))


@advent.solver(5, part=2)
def solve2(buttons: list[Button]):
    # TODO: replace this maybe someday :P
    setrecursionlimit(10000)

    seen = set()
    search2(buttons, seen)
    return sum(seen)


def search1(buttons: list[Button], value: int = 0, depth: int = 0) -> set[int]:
    seen = {value}
    if depth == 3:
        return seen
    for button in buttons:
        button_value = press(button, value)
        seen |= search1(buttons, button_value, depth + 1)
    return seen


def search2(buttons: list[Button], seen: set[int], value: int = 0) -> None:
    seen.add(value)
    for button in buttons:
        button_value = press(button, value)
        if button_value > 9999 or button_value in seen:
            continue
        search2(buttons, seen, button_value)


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
            value = int(str(value).replace(str(button.primary), str(button.secondary)))
        case 'oct':
            value = int(oct(value)[2:])
        case 'bksp':
            value //= 10
    return value
