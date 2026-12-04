from typing import Generic, Iterator, Optional, TypeVar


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
        """Add an item to the end of the list."""
        node = Node(data)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            assert self.tail is not None
            self.tail.next = node
            self.tail = node
        self.size += 1

    def __iter__(self) -> Iterator[T]:
        """Loop through the list from head to tail."""
        current = self.head
        while current is not None:
            yield current.data
            current = current.next
