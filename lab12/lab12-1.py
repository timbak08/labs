from collections import Counter
from math import log2
from pathlib import Path
import struct

BASE = Path(__file__).resolve().parent


def entropy(data):
    if not data:
        return 0.0

    return -sum(
        (n / len(data)) * log2(n / len(data))
        for n in Counter(data).values()
    )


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
    output = BASE / 'results_1'
    output.mkdir(exist_ok=True)

    for name in FILES:
        data = (BASE / 'input' / name).read_bytes()

        compressed = lzw_encode(data)

        assert lzw_decode(compressed) == data

        (output / (name + '.lzw')).write_bytes(compressed)

        show(name + ' original', data, data)
        show(name + ' LZW', data, compressed)


if __name__ == '__main__':
    main()