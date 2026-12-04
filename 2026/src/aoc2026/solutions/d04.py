from io import TextIOWrapper

from ..lib import advent


@advent.parser(4)
def parse(file: TextIOWrapper):
    return [line.strip() for line in file]


@advent.solver(4, part=1)
def solve1(barcodes: list[str]):
    return sum(min_chunk_size(barcode) for barcode in barcodes)


@advent.solver(4, part=2)
def solve2(barcodes: list[str]):
    return min_chunk_size(''.join(barcodes))


def min_chunk_size(barcode: str) -> int:
    for size in range(1, len(barcode) + 1):
        if check_size(barcode, size):
            return size
    return len(barcode)


def check_size(barcode: str, size: int) -> bool:
    if size == len(barcode):
        return True
    chunks = chunk(barcode, size)
    for i in range(size):
        if not index_equal(chunks, i):
            return False
    return True


def chunk(barcode: str, size: int) -> list[str]:
    chunks: list[str] = []
    offset = 0
    while offset < len(barcode):
        chunks.append(barcode[offset : size + offset])
        offset += size
    while len(chunks[-1]) < size:
        chunks[-1] += '?'
    return chunks


def index_equal(chunks: list[str], i: int) -> bool:
    instructions = set()
    for c in chunks:
        if c[i] != '?':
            instructions.add(c[i])
    return len(instructions) <= 1
