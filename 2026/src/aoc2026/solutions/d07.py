import re
from collections import deque
from dataclasses import dataclass
from io import TextIOWrapper
from typing import Literal

from aoc2026.lib.common.vec import Vec2

from ..lib import advent


@dataclass
class Instruction:
    type: Literal['absolute', 'offset', 'midpoint', 'endpoint']
    node: str
    v: Vec2 | None = None
    offset_node: str | None = None
    left_node: str | None = None
    right_node: str | None = None


@advent.parser(7)
def parse(file: TextIOWrapper) -> list[Instruction]:
    instructions: list[Instruction] = []
    for line in file:
        line = line.strip()
        if 'at' in line:
            node, xy = line.split(' is at ')
            pos = Vec2(*map(int, xy.split(',')))
            instructions.append(Instruction(type='absolute', node=node, v=pos))
        elif 'from' in line:
            parsed = re.match(r'([A-Z]+) is ([\-+0-9]+),([\-+0-9]+) from ([A-Z]+)', line)
            assert parsed, 'Failed to parse "from" line'
            node, x, y, offset_node = parsed.groups()
            instructions.append(Instruction(type='offset', node=node, v=Vec2(int(x), int(y)), offset_node=offset_node))
        elif 'between' in line:
            parsed = re.match(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', line)
            assert parsed, 'Failed to parse "between" line'
            node, left, right = parsed.groups()
            instructions.append(Instruction(type='midpoint', node=node, left_node=left, right_node=right))

    return instructions


@advent.solver(7, part=1)
def solve1(instructions: list[Instruction]) -> str:
    positions: dict[str, Vec2] = {}
    q = deque(instructions)
    while not positions.get('SHOVEL'):
        curr = q.popleft()
        match curr.type:
            case 'absolute':
                assert curr.v
                positions[curr.node] = curr.v
            case 'midpoint':
                assert curr.left_node and curr.right_node
                if not positions.get(curr.left_node) or not positions.get(curr.right_node):
                    q.append(curr)
                else:
                    positions[curr.node] = positions[curr.left_node].midpoint(positions[curr.right_node])
            case 'offset':
                assert curr.offset_node and curr.v
                if not positions.get(curr.offset_node):
                    q.append(curr)
                else:
                    positions[curr.node] = positions[curr.offset_node] + curr.v

    return positions['SHOVEL'].answer_format()


@advent.solver(7, part=2)
def solve2(instructions: list[Instruction]):
    return None


def solve_positions(q: deque[Instruction], positions: dict[str, Vec2]):
    # get all the knowns that we can
    full_loop = 0

    while full_loop <= len(q):
        curr = q.popleft()
        full_loop += 1
        match curr.type:
            case 'absolute':
                assert curr.v
                positions[curr.node] = curr.v
                full_loop = 0
            case 'midpoint':
                assert curr.left_node and curr.right_node
                if not positions.get(curr.left_node) or not positions.get(curr.right_node):
                    q.append(curr)
                else:
                    positions[curr.node] = positions[curr.left_node].midpoint(positions[curr.right_node])
                    full_loop = 0
            case 'offset':
                assert curr.offset_node and curr.v
                if not positions.get(curr.offset_node):
                    q.append(curr)
                else:
                    positions[curr.node] = positions[curr.offset_node] + curr.v
                    full_loop = 0
            case 'endpoint':
                assert curr.left_node and curr.right_node
                if not positions.get(curr.left_node) or not positions.get(curr.right_node):
                    q.append(curr)
                else:
                    positions[curr.node] = 2 * positions[curr.left_node] - positions[curr.right_node]


def guess(q: deque[Instruction], positions: dict[str, Vec2]):
    # notes mostly for part 2 (still in progress)
    #
    # flip leftover instructions that are in the form KNOWN is <something>
    # ==========================================================
    # Case 1: Reverse offset
    # This one is easy. We can use same "offset" node type, just need to negate
    # the offset vector and flip the nodes.
    #
    # KNOWN is X,Y from A => KNOWN = A + (X,Y)
    #                     =>     A = KNOWN - (X,Y)
    # ==========================================================
    # Case 2: Reverse midpoint
    # Needs a new node type like "endpoint" because it covers an equation form
    # that isn't in the standard instruction set.
    #
    # KNOWN is between A and B => KNOWN = (A + B) // 2
    #                          =>     A = 2*KNOWN - B
    #                          =>     B = 2*KNOWN - A
    q = q.copy()
    positions = positions.copy()
    while q:
        solve_positions(q, positions)
        new_q: deque[Instruction] = deque()
        found = False
        for ins in q:
            flipped = flip(ins, positions)
            if flipped:
                found = True
                for f in flipped:
                    new_q.append(f)
            else:
                new_q.append(ins)
        q = new_q

        if not found:
            break

    return q, positions


def flip(ins: Instruction, positions: dict[str, Vec2] | None = None) -> list[Instruction]:
    new = []
    if ins.type == 'offset' and (not positions or ins.node in positions):
        assert ins.offset_node and ins.v
        new.append(
            Instruction(
                type='offset',
                node=ins.offset_node,
                offset_node=ins.node,
                v=-1 * ins.v,
            )
        )
    if ins.type == 'midpoint' and (not positions or (ins.node in positions and ins.left_node in positions)):
        assert ins.right_node
        new.append(
            Instruction(
                type='endpoint',
                node=ins.right_node,
                left_node=ins.node,
                right_node=ins.left_node,
            )
        )
    if ins.type == 'midpoint' and (not positions or (ins.node in positions and ins.right_node in positions)):
        assert ins.left_node
        new.append(
            Instruction(
                type='endpoint',
                node=ins.left_node,
                left_node=ins.node,
                right_node=ins.right_node,
            )
        )
    return new
