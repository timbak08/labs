import random
from statistics import mean

from experiment import SIZES, REPEATS
from trees import avl_insert, bst_insert, balance_stats

TREES = [('BST', bst_insert), ('AVL', avl_insert)]


def main():
    rng = random.Random(2026)

    for n in SIZES:
        stats = {'BST': [], 'AVL': []}

        for _ in range(REPEATS):
            values = list(range(n))
            rng.shuffle(values)

            for name, insert in TREES:
                root = None
                for key in values:
                    root = insert(root, key)

                stats[name].append(balance_stats(root))

        for name, _ in TREES:
            max_difference = mean(s[0] for s in stats[name])
            avg_difference = mean(s[1] for s in stats[name])

            print(
                f'{name}, N={n}: '
                f'max |d|={max_difference:.3f}, '
                f'среднее |d|={avg_difference:.5f} '
                f'(средние по {REPEATS} повторам)'
            )


if __name__ == '__main__':
    main()
