import random
from math import log2
from statistics import median

from experiment import SIZES, COUNT, REPEATS, measure
from trees import avl_insert, avl_delete, height


def main():
    for order in ['Случайные', 'Упорядоченные']:
        rng = random.Random(2026)

        for n in SIZES:
            times = []
            heights = []

            for _ in range(REPEATS):
                # В дереве чётные ключи, новые ключи нечётные.
                values = list(range(0, 2 * n, 2))
                if order == 'Случайные':
                    rng.shuffle(values)

                new_keys = rng.sample(range(1, 2 * n, 2), COUNT)
                search_keys = rng.sample(values, COUNT)
                delete_keys = rng.sample(values, COUNT)

                if order == 'Упорядоченные':
                    new_keys.sort()
                    search_keys.sort()
                    delete_keys.sort()

                root = None
                for key in values:
                    root = avl_insert(root, key)

                heights.append(height(root))
                times.append(measure(
                    root, avl_insert, avl_delete,
                    new_keys, search_keys, delete_keys
                ))

            insert_time, delete_time, search_time = [
                median(t[i] for t in times) for i in range(3)
            ]
            h = median(heights)

            print(
                f'{order}, N={n}: '
                f'вставка={insert_time:.3f} мкс, '
                f'удаление={delete_time:.3f} мкс, '
                f'поиск={search_time:.3f} мкс, '
                f'h={h}, log2(N)={log2(n):.3f}'
            )


if __name__ == '__main__':
    main()
