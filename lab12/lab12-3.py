from collections import Counter
from math import log2
from pathlib import Path

BASE = Path(__file__).resolve().parent


def entropy(data):
    if not data:
        return 0.0

    return -sum(
        (n / len(data)) * log2(n / len(data))
        for n in Counter(data).values()
    )


# Статические словари
DICTIONARIES = {
    'system.log': [
        b'INFO',
        b'WARNING',
        b'ERROR',
        b' service=',
        b' request completed',
        b' connection failed',
        b' timeout',
        b'2026-11-30 '
    ],

    'data.json': [
        b'"status":',
        b'"success"',
        b'"error"',
        b'"user_id":',
        b'"active":',
        b'true',
        b'false'
    ],

    'page.html': [
        b'<div class="item">',
        b'</div>',
        b'<span>',
        b'</span>',
        b'<p>',
        b'</p>',
        b'<html>',
        b'</html>',
        b'<body>',
        b'</body>'
    ]
}


# Сжатие
def static_encode(data, dictionary):
    result = bytearray()
    i = 0

    while i < len(data):
        best = None

        for j, phrase in enumerate(dictionary):
            if data.startswith(phrase, i):
                if best is None or len(phrase) > len(dictionary[best]):
                    best = j

        # Если нашли фразу в словаре
        if best is not None:
            result.append(best + 1)
            i += len(dictionary[best])

        # Если фраза отсутствует
        else:
            b = data[i]

            if b <= len(dictionary):
                result.append(0)

            result.append(b)
            i += 1

    return bytes(result)


# Распаковка
def static_decode(data, dictionary):
    result = bytearray()
    i = 0

    while i < len(data):
        b = data[i]
        i += 1

        if b == 0:
            result.append(data[i])
            i += 1

        elif b <= len(dictionary):
            result.extend(dictionary[b - 1])

        else:
            result.append(b)

    return bytes(result)


def show(name, original, data):
    print(
        f'{name}: {len(data)} bytes, '
        f'H={entropy(data):.5f}, '
        f'K={len(original)/len(data):.5f}'
    )


def main():
    output = BASE / 'results_3'
    output.mkdir(exist_ok=True)

    for name, dictionary in DICTIONARIES.items():

        data = (BASE / 'input' / name).read_bytes()

        compressed = static_encode(data, dictionary)
        assert static_decode(compressed, dictionary) == data

        (output / (name + '.static')).write_bytes(compressed)

        show(name + ' original', data, data)
        show(name + ' static', data, compressed)


if __name__ == '__main__':
    main()