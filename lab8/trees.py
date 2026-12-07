class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.height = 1


def height(node):
    if node is None:
        return 0
    return node.height


def update_height(node):
    node.height = max(height(node.left), height(node.right)) + 1


def difference(node):
    return height(node.right) - height(node.left)


# Левый поворот
def rotate_left(node):
    right = node.right
    node.right = right.left
    right.left = node

    update_height(node)
    update_height(right)
    return right


# Правый поворот
def rotate_right(node):
    left = node.left
    node.left = left.right
    left.right = node

    update_height(node)
    update_height(left)
    return left


def balance(node):
    update_height(node)

    if difference(node) == 2:
        if difference(node.right) < 0:
            node.right = rotate_right(node.right)
        return rotate_left(node)

    if difference(node) == -2:
        if difference(node.left) > 0:
            node.left = rotate_left(node.left)
        return rotate_right(node)

    return node


def avl_insert(node, key):
    if node is None:
        return Node(key)

    if key < node.key:
        node.left = avl_insert(node.left, key)
    elif key > node.key:
        node.right = avl_insert(node.right, key)
    else:
        return node

    return balance(node)


def avl_delete(node, key):
    if node is None:
        return None

    if key < node.key:
        node.left = avl_delete(node.left, key)
    elif key > node.key:
        node.right = avl_delete(node.right, key)
    else:
        if node.left is None:
            return node.right
        if node.right is None:
            return node.left

        # Как в примере лекции, берём максимум левого поддерева.
        prev_node = node.left
        while prev_node.right is not None:
            prev_node = prev_node.right

        node.key = prev_node.key
        node.left = avl_delete(node.left, prev_node.key)

    return balance(node)


# Поиск одинаковый для обоих деревьев
def search(node, key):
    while node is not None:
        if key == node.key:
            return node
        if key < node.key:
            node = node.left
        else:
            node = node.right

    return None


# Обычное дерево поиска
def bst_insert(node, key):
    if node is None:
        return Node(key)

    if key < node.key:
        node.left = bst_insert(node.left, key)
    elif key > node.key:
        node.right = bst_insert(node.right, key)

    return node


def bst_delete(node, key):
    if node is None:
        return None

    if key < node.key:
        node.left = bst_delete(node.left, key)
    elif key > node.key:
        node.right = bst_delete(node.right, key)
    else:
        if node.left is None:
            return node.right
        if node.right is None:
            return node.left

        prev_node = node.left
        while prev_node.right is not None:
            prev_node = prev_node.right

        node.key = prev_node.key
        node.left = bst_delete(node.left, prev_node.key)

    return node


# Разница высот для каждой вершины любого из двух деревьев
def balance_differences(root):
    differences = {}

    def walk(node):
        if node is None:
            return 0

        left = walk(node.left)
        right = walk(node.right)
        differences[node.key] = right - left
        return max(left, right) + 1

    walk(root)
    return differences


def balance_stats(root):
    values = [abs(d) for d in balance_differences(root).values()]
    if not values:
        return 0, 0.0
    return max(values), sum(values) / len(values)
