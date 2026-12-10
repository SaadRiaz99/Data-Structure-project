"""Tests for LinkedList, Stack and the Patient model."""

import unittest

from hospital_emergency.data_structures.linked_list import LinkedList
from hospital_emergency.data_structures.stack import Stack
from hospital_emergency.models.patient import Patient


class LinkedListTests(unittest.TestCase):
    def build(self, *values: int) -> LinkedList:
        items: LinkedList[int] = LinkedList()
        for value in values:
            items.append(value)
        return items

    def test_append_and_len(self) -> None:
        items = self.build(1, 2, 3)
        self.assertEqual(list(items), [1, 2, 3])
        self.assertEqual(len(items), 3)
        self.assertEqual(items.tail.data, 3)

    def test_prepend(self) -> None:
        items = self.build(2)
        items.prepend(1)
        self.assertEqual(items.to_list(), [1, 2])
        empty: LinkedList[int] = LinkedList()
        empty.prepend(9)
        self.assertEqual(empty.tail.data, 9)

    def test_find(self) -> None:
        items = self.build(1, 2, 3)
        self.assertEqual(items.find(lambda v: v > 1), 2)
        self.assertIsNone(items.find(lambda v: v > 5))

    def test_remove_head_middle_tail(self) -> None:
        items = self.build(1, 2, 3, 4)
        self.assertEqual(items.remove_first(lambda v: v == 1), 1)
        self.assertEqual(items.remove_first(lambda v: v == 3), 3)
        self.assertEqual(items.remove_first(lambda v: v == 4), 4)
        self.assertEqual(items.to_list(), [2])
        self.assertEqual(len(items), 1)
        self.assertIs(items.head, items.tail)

    def test_append_after_removing_tail_keeps_order(self) -> None:
        items = self.build(1, 2)
        items.remove_first(lambda v: v == 2)
        items.append(5)
        self.assertEqual(items.to_list(), [1, 5])

    def test_remove_only_item_empties_list(self) -> None:
        items = self.build(7)
        items.remove_first(lambda v: v == 7)
        self.assertTrue(items.is_empty())
        self.assertIsNone(items.head)
        self.assertIsNone(items.tail)
        items.append(8)
        self.assertEqual(items.to_list(), [8])

    def test_remove_missing_returns_none(self) -> None:
        items = self.build(1)
        self.assertIsNone(items.remove_first(lambda v: v == 2))
        self.assertEqual(len(items), 1)

    def test_clear(self) -> None:
        items = self.build(1, 2)
        items.clear()
        self.assertEqual(items.to_list(), [])
        self.assertEqual(len(items), 0)


class StackTests(unittest.TestCase):
    def test_lifo_order_and_size(self) -> None:
        stack: Stack[int] = Stack()
        self.assertIsNone(stack.pop())
        self.assertIsNone(stack.peek())
        stack.push(1)
        stack.push(2)
        self.assertEqual(len(stack), 2)
        self.assertEqual(stack.size(), 2)
        self.assertEqual(stack.peek(), 2)
        self.assertEqual(stack.pop(), 2)
        self.assertEqual(stack.pop(), 1)
        self.assertTrue(stack.is_empty())

    def test_clear(self) -> None:
        stack: Stack[int] = Stack()
        stack.push(1)
        stack.clear()
        self.assertTrue(stack.is_empty())


class PatientModelTests(unittest.TestCase):
    def test_valid_patient(self) -> None:
        patient = Patient(1, "  Alice  ", 30, 1)
        self.assertEqual(patient.name, "Alice")
        self.assertEqual(patient.severity_label, "Critical")
        self.assertEqual(
            patient.to_dict(),
            {"patient_id": 1, "name": "Alice", "age": 30, "severity_level": 1},
        )

    def test_invalid_fields_are_rejected(self) -> None:
        invalid = [
            (0, "A", 30, 1),
            (-5, "A", 30, 1),
            (True, "A", 30, 1),
            ("1", "A", 30, 1),
            (1, "", 30, 1),
            (1, "   ", 30, 1),
            (1, "A", -1, 1),
            (1, "A", 121, 1),
            (1, "A", 30, 0),
            (1, "A", 30, 5),
            (1, "A", 30, 2.0),
        ]
        for args in invalid:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Patient(*args)


if __name__ == "__main__":
    unittest.main()
