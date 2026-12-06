from collections import defaultdict
from heapq import heappop, heappush
from io import TextIOWrapper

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


@advent.solver(6, part=1)
def solve1(connections: defaultdict[int, list[int]]) -> int:
    # GOAL: find the light that is the same distance from all 4 corners

    corner_dists = []
    for src, dst in connections.items():
        if len(dst) == 2:
            corner_dists.append(find_distances(src, connections))

    for id in connections:
        shared = set()
        for dists in corner_dists:
            shared.add(dists[id])
        if len(shared) == 1:
            return id
    return -1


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


@advent.solver(6, part=2)
def solve2(ipt):
    return 0
