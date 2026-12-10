"""Singly linked list with a tail pointer for O(1) appends."""

from typing import Callable, Generic, Iterator, List, Optional, TypeVar


T = TypeVar("T")


class Node(Generic[T]):
    """A single node in the linked list."""

    def __init__(self, data: T) -> None:
        self.data = data
        self.next: Optional["Node[T]"] = None


class LinkedList(Generic[T]):
    """A simple singly linked list with a tail pointer for fast appends."""

    def __init__(self) -> None:
        self.head: Optional[Node[T]] = None
        self.tail: Optional[Node[T]] = None
        self.size = 0

    def append(self, data: T) -> None:
        """Add an item to the end of the list in O(1)."""
        node = Node(data)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self.size += 1

    def prepend(self, data: T) -> None:
        """Add an item to the front of the list in O(1)."""
        node = Node(data)
        node.next = self.head
        self.head = node
        if self.tail is None:
            self.tail = node
        self.size += 1

    def find(self, predicate: Callable[[T], bool]) -> Optional[T]:
        """Return the first item matching ``predicate``, or None."""
        for item in self:
            if predicate(item):
                return item
        return None

    def remove_first(self, predicate: Callable[[T], bool]) -> Optional[T]:
        """Unlink and return the first item matching ``predicate``, or None."""
        previous: Optional[Node[T]] = None
        current = self.head
        while current is not None:
            if predicate(current.data):
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                if current is self.tail:
                    self.tail = previous
                self.size -= 1
                return current.data
            previous = current
            current = current.next
        return None

    def clear(self) -> None:
        """Remove every item."""
        self.head = None
        self.tail = None
        self.size = 0

    def is_empty(self) -> bool:
        return self.size == 0

    def to_list(self) -> List[T]:
        return list(self)

    def __len__(self) -> int:
        return self.size

    def __iter__(self) -> Iterator[T]:
        """Loop through the list from head to tail."""
        current = self.head
        while current is not None:
            yield current.data
            current = current.next
