from collections import defaultdict, deque
from heapq import heappop, heappush
from io import TextIOWrapper

from aoc2026.lib.common.vec import Vec2, XYDir

from ..lib import advent


@advent.parser(6)
def parse(file: TextIOWrapper) -> defaultdict[int, list[int]]:
    connections = defaultdict(list)
    for line in file:
        s, d = line.strip().split('-')
        src = int(s)
        for id in d.split(','):
            dst = int(id)
            connections[src].append(dst)
            connections[dst].append(src)
    return connections


INF = 10**32


@advent.solver(6)
def solve1(connections: defaultdict[int, list[int]]) -> tuple[int, str]:
    corner_dists = {}
    for src, dst in connections.items():
        if len(dst) == 2:
            corner_dists[src] = find_distances(src, connections)

    # part 1 is pretty straightforward, just find the ID where the distance
    # between all 4 corners (aka IDs with 2 connections) is equidistant.
    center_id = 0
    center_dist = 0
    for id in connections:
        shared: set[int] = set(dists[id] for dists in corner_dists.values())
        if len(shared) == 1:
            center_id = id
            center_dist = shared.pop()
            break

    # given the coords from the part 2 description, find all coords that might
    # be the center by comparing the manhattan distances from the coords
    coords = {
        1: Vec2(47, 30),
        2: Vec2(29, 59),
        3: Vec2(56, 35),
    }
    possible_centers = find_possible_coords(center_id, connections, coords)
    possible_corners = [find_possible_coords(id, connections, coords) for id in corner_dists]

    # the real center is the only one where all the possible corners are equidistant from it
    center = find_real_center(possible_corners, possible_centers, center_dist)
    assert center
    coords[center_id] = center

    # This is where it gets "fun". Compare all the possible coordinates for id=2026
    # to the possible corners from earlier and the newly found center. If there any
    # coordinates that match the distances from all those coordinates then we have
    # our actual answer. Otherwise there will be empty lists within "possible_corners"
    # I'm almost certain this is not a generalized solution but it worked out for me so I'll take it.
    answer = Vec2()
    for maybe_answer in find_possible_coords(2026, connections, coords, start_id=center_id):
        valid = True
        valid_corners = [
            find_possible_coords(id, connections, {**coords, 2026: maybe_answer}, start_id=center_id)
            for id in corner_dists
        ]
        for line in valid_corners:
            if not line:
                valid = False
                break
        if valid:
            answer = maybe_answer
            break

    return center_id, f'{answer.x},{answer.y}'


def find_distances(src: int, connections: defaultdict[int, list[int]]) -> dict[int, int]:
    dists = {}
    dists[src] = 0
    q = [(src, 0)]

    while q:
        (curr, local_dist) = heappop(q)
        if local_dist > dists[curr]:
            continue
        dist = dists[curr] + 1
        for conn in connections[curr]:
            if conn not in dists or dist < dists[conn]:
                dists[conn] = dist
                heappush(q, (conn, dist))

    return dists


def find_possible_coords(
    dst_id: int, connections: defaultdict[int, list[int]], coords: dict[int, Vec2], start_id: int = 1
) -> list[Vec2]:
    known_coords_dists = {id: find_distances(id, connections) for id in coords}

    q = deque([coords[start_id]])
    seen = set()
    possible = []
    while q:
        v = q.popleft()
        if v in seen:
            continue
        if v.x < 0 or v.x > 100 or v.y < 0 or v.y > 100:
            continue
        seen.add(v)
        if all(v.manhattan_distance(coords[i]) == known_coords_dists[i][dst_id] for i in coords):
            possible.append(v)
            continue
        q.append(v + XYDir.N)
        q.append(v + XYDir.E)
        q.append(v + XYDir.S)
        q.append(v + XYDir.W)
    return possible


def find_real_center(possible_corners: list[list[Vec2]], possible_centers: list[Vec2], center_dist: int):
    assert len(possible_corners) == 4

    for center in possible_centers:
        for a in possible_corners[0]:
            for b in possible_corners[1]:
                for c in possible_corners[2]:
                    for d in possible_corners[3]:
                        if all(coord.manhattan_distance(center) == center_dist for coord in [a, b, c, d]):
                            return center
