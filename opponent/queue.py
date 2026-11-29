"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from game.contracts import Position


@dataclass
class _Node:
    """Store one board position and a link to the next node.

    Attributes:
        position (Position): Board cell stored in this node.
        next (Optional[_Node]): Next node in the queue, if one exists.
    """

    position: Position
    next: Optional[_Node] = None


class Queue:
    """Store board positions in first-in, first-out order.

    Attributes:
        _front (Optional[_Node]): First node to remove.
        _rear (Optional[_Node]): Most recently added node.
    """

    def __init__(self) -> None:
        """Create an empty queue."""
        self._front: Optional[_Node] = None
        self._rear: Optional[_Node] = None

    def is_empty(self) -> bool:
        """Check whether the queue contains any positions.

        Returns:
            bool: True if the queue is empty.
        """
        return self._front is None

    def enqueue(self, position: Position) -> None:
        """Add a board position to the rear of the queue.

        Args:
            position (Position): Board cell to add.
        """
        node = _Node(position)

        if self._rear is None:
            self._front = node
        else:
            self._rear.next = node

        self._rear = node

    def dequeue(self) -> Position:
        """Remove and return the position at the front of the queue.

        Returns:
            Position: The earliest position still in the queue.

        Raises:
            IndexError: If the queue is empty.
        """
        node = self._front
        if node is None:
            raise IndexError("Cannot dequeue from an empty queue.")

        self._front = node.next
        if self._front is None:
            self._rear = None

        return node.position