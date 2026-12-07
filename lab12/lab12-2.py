from collections import Counter
from math import log2
from pathlib import Path
import heapq
import struct

BASE = Path(__file__).resolve().parent


def entropy(data):
    if not data:
        return 0.0

    return -sum(
        (n / len(data)) * log2(n / len(data))
        for n in Counter(data).values()
    )


# Сжатие LZW
def lzw_encode(data):
    dictionary = {bytes([i]): i for i in range(256)}

    w = b''
    result = bytearray()

    for b in data:
        c = bytes([b])

        if w + c in dictionary:
            w += c
        else:
            result.extend(
                struct.pack('>H', dictionary[w])
            )

            if len(dictionary) < 65536:
                dictionary[w + c] = len(dictionary)

            w = c

    if w:
        result.extend(
            struct.pack('>H', dictionary[w])
        )

    return bytes(result)


# Распаковка LZW
def lzw_decode(data):
    dictionary = {i: bytes([i]) for i in range(256)}

    codes = [
        x[0] for x in struct.iter_unpack('>H', data)
    ]

    if not codes:
        return b''

    w = dictionary[codes[0]]
    result = bytearray(w)

    for code in codes[1:]:
        if code in dictionary:
            entry = dictionary[code]
        elif code == len(dictionary):
            entry = w + w[:1]
        else:
            raise ValueError('Invalid LZW code')

        result.extend(entry)

        if len(dictionary) < 65536:
            dictionary[len(dictionary)] = w + entry[:1]

        w = entry

    return bytes(result)


# Построение дерева и кодов Хаффмана
def huffman_codes(freq):
    heap = [
        (n, b, b) for b, n in sorted(freq.items())
    ]

    heapq.heapify(heap)

    number = 256

    while len(heap) > 1:
        n1, _, left = heapq.heappop(heap)
        n2, _, right = heapq.heappop(heap)

        heapq.heappush(
            heap,
            (n1 + n2, number, (left, right))
        )

        number += 1

    codes = {}

    def walk(node, code):
        if isinstance(node, int):
            codes[node] = code or '0'
        else:
            walk(node[0], code + '0')
            walk(node[1], code + '1')

    if heap:
        walk(heap[0][2], '')

    return codes


# Сжатие Хаффманом
def huffman_encode(data):
    freq = Counter(data)
    codes = huffman_codes(freq)

    result = bytearray(
        struct.pack('>H', len(freq))
    )

    # Записываем таблицу частот
    for b, n in sorted(freq.items()):
        result.extend(struct.pack('>BQ', b, n))

    buffer = 0
    bits = 0

    for b in data:
        for bit in codes[b]:
            buffer = (buffer << 1) | int(bit)
            bits += 1

            if bits == 8:
                result.append(buffer)
                buffer = 0
                bits = 0
    if bits:
        result.append(buffer << (8 - bits))
    return bytes(result)


# Распаковка Хаффмана
def huffman_decode(data):
    count = struct.unpack_from('>H', data)[0]
    freq = {}
    pos = 2
    for _ in range(count):
        b, n = struct.unpack_from('>BQ', data, pos)
        freq[b] = n
        pos += 9
    total = sum(freq.values())
    if total == 0:
        return b''
    reverse = {
        code: b
        for b, code in huffman_codes(freq).items()
    }
    result = bytearray()
    code = ''
    for b in data[pos:]:
        for bit in format(b, '08b'):
            code += bit
            if code in reverse:
                result.append(reverse[code])
                code = ''
                if len(result) == total:
                    return bytes(result)



FILES = [
    'text.txt',
    'program.py',
    'system.log',
    'data.json',
    'page.html'
]


def show(name, original, data):
    print(
        f'{name}: {len(data)} bytes, '
        f'H={entropy(data):.5f}, '
        f'K={len(original)/len(data):.5f}'
    )


def main():
    output = BASE / 'results_2'
    output.mkdir(exist_ok=True)

    for name in FILES:
        data = (BASE / 'input' / name).read_bytes()

        compressed = lzw_encode(data)
        combined = huffman_encode(compressed)
        huff = huffman_encode(data)

        # Проверяем корректность распаковки
        assert lzw_decode(huffman_decode(combined)) == data
        assert huffman_decode(huff) == data

        (output / (name + '.lzw')).write_bytes(compressed)
        (output / (name + '.lzw.huf')).write_bytes(combined)
        (output / (name + '.huf')).write_bytes(huff)

        show(name + ' original', data, data)
        show(name + ' LZW', data, compressed)
        show(name + ' LZW + Huffman', data, combined)
        show(name + ' Huffman', data, huff)


if __name__ == '__main__':
    main()