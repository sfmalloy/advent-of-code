import re
from collections import deque
from dataclasses import dataclass
from io import TextIOWrapper
from typing import Literal

from aoc2026.lib.common.vec import Vec2

from ..lib import advent


@dataclass(frozen=True, eq=True)
class Instruction:
    type: Literal['absolute', 'offset', 'midpoint']
    node: str
    v: Vec2 | None = None
    offset_node: str | None = None
    left_node: str | None = None
    right_node: str | None = None

    def __repr__(self) -> str:
        match self.type:
            case 'absolute':
                return f'{self.node} = {self.v}'
            case 'offset':
                return f'{self.node} = {self.v} + {self.offset_node}'
            case 'midpoint':
                return f'{self.node} = ({self.left_node} + {self.right_node}) / 2'

    def __str__(self) -> str:
        return self.__repr__()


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
    node_index = {}
    all_nodes = set()
    for i in sorted(instructions, key=lambda i: i.node):
        all_nodes.add(i.node)
        if i.offset_node:
            all_nodes.add(i.offset_node)
        if i.left_node:
            all_nodes.add(i.left_node)
        if i.right_node:
            all_nodes.add(i.right_node)

    for i, node in enumerate(sorted(all_nodes)):
        node_index[node] = i

    # seperate matrices for x and y components of vectors since they're independent
    x_matrix = []
    y_matrix = []
    for i in sorted(instructions, key=lambda i: i.node):
        x_row = [0 for _ in range(len(node_index) + 1)]
        y_row = [0 for _ in range(len(node_index) + 1)]

        # let K be some constant, (either an X or Y component of constant vector V)
        match i.type:
            case 'absolute':
                # a = K
                assert i.v

                x_row[node_index[i.node]] = 1
                x_row[-1] = i.v.x

                y_row[node_index[i.node]] = 1
                y_row[-1] = i.v.y
            case 'midpoint':
                # a = (b+c) / 2 -> 2*a - b - c = 0
                assert i.left_node and i.right_node

                x_row[node_index[i.node]] = 2
                x_row[node_index[i.left_node]] = -1
                x_row[node_index[i.right_node]] = -1

                y_row[node_index[i.node]] = 2
                y_row[node_index[i.left_node]] = -1
                y_row[node_index[i.right_node]] = -1
            case 'offset':
                # a = b + K -> a - b = K
                assert i.offset_node and i.v

                x_row[node_index[i.node]] = 1
                x_row[node_index[i.offset_node]] = -1
                x_row[-1] = i.v.x

                y_row[node_index[i.node]] = 1
                y_row[node_index[i.offset_node]] = -1
                y_row[-1] = i.v.y

        x_matrix.append(x_row)
        y_matrix.append(y_row)

    reduce_matrix(x_matrix)
    reduce_matrix(x_matrix[::-1])

    reduce_matrix(y_matrix)
    reduce_matrix(y_matrix[::-1])

    x = 0
    y = 0
    for r in x_matrix:
        if r[node_index['X']] != 0:
            x = r[-1]
            break
    for r in y_matrix:
        if r[node_index['X']] != 0:
            y = r[-1]
            break
    return f'{int(x)},{int(y)}'


def reduce_matrix(m: list[list[int | float]]):
    R = 0
    while R < len(m):
        C = 0
        while m[R][C] == 0:
            C += 1
        for r in range(R + 1, len(m)):
            if m[r][C] != 0:
                K = -(m[r][C] / m[R][C])
                for c in range(0, len(m[r])):
                    m[r][c] += K * m[R][c]
        if m[R][C] != 1:
            K = 1 / m[R][C]
            for c in range(len(m[R])):
                m[R][c] *= K
        R += 1
