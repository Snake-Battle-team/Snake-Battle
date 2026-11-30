"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

import unittest

from opponent.queue import Queue


class QueueTests(unittest.TestCase):
    """Check the FIFO operations used by the opponent's search."""

    def setUp(self) -> None:
        """Start each test with an empty queue."""
        self.queue = Queue()

    def test_interleaved_operations_preserve_fifo_order(self) -> None:
        """Process waiting positions before positions discovered later."""
        self.queue.enqueue((1, 0))
        self.queue.enqueue((0, 1))

        self.assertEqual(self.queue.dequeue(), (1, 0))
        self.queue.enqueue((2, 0))

        self.assertEqual(self.queue.dequeue(), (0, 1))
        self.assertEqual(self.queue.dequeue(), (2, 0))
        self.assertTrue(self.queue.is_empty())

    def test_dequeue_from_empty_queue_raises_index_error(self) -> None:
        """Signal that there is no position to remove."""
        self.assertTrue(self.queue.is_empty())

        with self.assertRaises(IndexError):
            self.queue.dequeue()

    def test_queue_can_be_reused_after_removing_last_position(self) -> None:
        """Accept a new position after the queue has been emptied."""
        self.queue.enqueue((3, 1))
        self.assertEqual(self.queue.dequeue(), (3, 1))
        self.assertTrue(self.queue.is_empty())

        self.queue.enqueue((4, 1))

        self.assertFalse(self.queue.is_empty())
        self.assertEqual(self.queue.dequeue(), (4, 1))
        self.assertTrue(self.queue.is_empty())