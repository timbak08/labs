from time import perf_counter_ns

from trees import search

SIZES = [1000, 2000, 5000, 10000, 20000, 50000, 100000]
COUNT = 10
REPEATS = 7


def measure(root, insert, delete, new_keys, search_keys, delete_keys):
    start = perf_counter_ns()
    for key in search_keys:
        search(root, key)
    search_time = (perf_counter_ns() - start) / COUNT / 1000

    start = perf_counter_ns()
    for key in new_keys:
        root = insert(root, key)
    insert_time = (perf_counter_ns() - start) / COUNT / 1000

    # Возвращаем размер дерева к N вне замера времени.
    for key in new_keys:
        root = delete(root, key)

    start = perf_counter_ns()
    for key in delete_keys:
        root = delete(root, key)
    delete_time = (perf_counter_ns() - start) / COUNT / 1000

    return insert_time, delete_time, search_time
