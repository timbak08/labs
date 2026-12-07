import random
from statistics import median

from experiment import SIZES, COUNT, REPEATS, measure
from trees import avl_insert, avl_delete, bst_insert, bst_delete

TREES = [
    ('BST', bst_insert, bst_delete),
    ('AVL', avl_insert, avl_delete)
]


def main():
    rng = random.Random(2026)
    rows = []

    for n in SIZES:
        times = {'BST': [], 'AVL': []}

        for repeat in range(REPEATS):
            values = list(range(0, 2 * n, 2))
            rng.shuffle(values)
            new_keys = rng.sample(range(1, 2 * n, 2), COUNT)
            search_keys = rng.sample(values, COUNT)
            delete_keys = rng.sample(values, COUNT)

            # Одинаковые данные и запросы, порядок замеров чередуется.
            order = TREES if repeat % 2 == 0 else TREES[::-1]
            for name, insert, delete in order:
                root = None
                for key in values:
                    root = insert(root, key)

                times[name].append(measure(
                    root, insert, delete,
                    new_keys, search_keys, delete_keys
                ))

        for name, _, _ in TREES:
            insert_time, delete_time, search_time = [
                median(t[i] for t in times[name]) for i in range(3)
            ]
            rows.append([
                n, name, round(insert_time, 5),
                round(delete_time, 5), round(search_time, 5)
            ])

            print(
                f'{name}, N={n}: '
                f'вставка={insert_time:.3f} мкс, '
                f'удаление={delete_time:.3f} мкс, '
                f'поиск={search_time:.3f} мкс'
            )

    names = ['Вставка', 'Удаление', 'Поиск']
    print('\nОтношение времени AVL / BST (медиана по размерам):')
    for i, name in enumerate(names):
        ratios = [
            rows[j + 1][i + 2] / rows[j][i + 2]
            for j in range(0, len(rows), 2)
        ]
        print(f'{name}: {median(ratios):.3f}')


if __name__ == '__main__':
    main()
