import unittest

from hospital_emergency.algorithms.searching import binary_search
from hospital_emergency.algorithms.sorting import quick_sort
from hospital_emergency.data_structures.stack import Stack


class AlgorithmTests(unittest.TestCase):
    def test_quick_sort(self) -> None:
        self.assertEqual(quick_sort([4, 1, 3, 2]), [1, 2, 3, 4])

    def test_binary_search(self) -> None:
        self.assertEqual(binary_search([1, 2, 3, 4], 3), 2)
        self.assertEqual(binary_search([1, 2, 3, 4], 5), -1)

    def test_stack_undo(self) -> None:
        stack = Stack[int]()
        stack.push(101)
        self.assertEqual(stack.pop(), 101)
        self.assertTrue(stack.is_empty())


if __name__ == "__main__":
    unittest.main()
