"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

import unittest

from game.board import Board
from opponent.bfs import find_shortest_path


class BreadthFirstSearchTests(unittest.TestCase):
    """Check shortest paths on a board with occupied cells."""

    def test_direct_route_includes_start_and_target(self) -> None:
        """Follow a clear row from the AI head to the target."""
        board = Board(4, 2)
        start = (0, 0)
        target = (3, 0)

        path = find_shortest_path(board, start, target, {start})

        self.assertEqual(path, [(0, 0), (1, 0), (2, 0), (3, 0)])

    def test_path_goes_around_a_blocked_cell(self) -> None:
        """Use the shortest detour when a body blocks the direct route."""
        board = Board(3, 2)
        start = (0, 0)
        target = (2, 0)
        obstacles = {start, (1, 0)}

        path = find_shortest_path(board, start, target, obstacles)

        self.assertEqual(path, [(0, 0), (0, 1), (1, 1), (2, 1), (2, 0)])

    def test_unreachable_target_returns_none(self) -> None:
        """Return None when occupied cells separate the head from the food."""
        board = Board(3, 2)
        start = (0, 0)
        target = (2, 0)
        obstacles = {start, (1, 0), (1, 1)}

        path = find_shortest_path(board, start, target, obstacles)

        self.assertIsNone(path)

    def test_start_at_target_returns_a_single_cell(self) -> None:
        """Return a path of zero moves when the head is already at the target."""
        board = Board(3, 2)
        start = (1, 0)

        path = find_shortest_path(board, start, start, {start})

        self.assertEqual(path, [start])