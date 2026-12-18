class Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None


class BinaryTree:
    def __init__(self):
        self.root = None
        self._size = 0

    def insert(self, key, value):
        if self.root is None:
            self.root = Node(key, value)
            self._size += 1
            return
        current = self.root
        while True:
            if key == current.key:
                current.value = value
                break
            if key < current.key:
                if current.left is None:
                    current.left = Node(key, value)
                    self._size += 1
                    break
                current = current.left
            else:
                if current.right is None:
                    current.right = Node(key, value)
                    self._size += 1
                    break
                current = current.right

    def insert_sorted(self, pairs):
        if not pairs:
            return
        middle = len(pairs) // 2
        self.insert(*pairs[middle])
        self.insert_sorted(pairs[:middle])
        self.insert_sorted(pairs[middle + 1:])

    def search(self, key):
        current = self.root
        while current is not None:
            if key == current.key:
                return current.value
            current = current.left if key < current.key else current.right
        return None

    def _inorder(self, node):
        if node is not None:
            yield from self._inorder(node.left)
            yield node.value
            yield from self._inorder(node.right)

    def __iter__(self):
        return self._inorder(self.root)

    def __len__(self):
        return self._size


def binary_search(values, target):
    low, high = 0, len(values)
    while low < high:
        middle = (low + high) // 2
        if values[middle] < target:
            low = middle + 1
        else:
            high = middle
    return low
