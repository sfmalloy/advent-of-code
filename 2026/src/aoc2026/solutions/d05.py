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
    return sum(search(buttons, 3))


@advent.solver(5, part=2)
def solve2(buttons: list[Button]):
    return 0


def search(buttons: list[Button], max_depth: int, value: int = 0, depth: int = 0) -> set[int]:
    seen = {value}
    if depth == max_depth:
        return seen
    for button in buttons:
        button_value = press(button, value)
        seen |= search(buttons, max_depth, button_value, depth + 1)
    return seen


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
