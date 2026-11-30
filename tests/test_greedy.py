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
from game.contracts import Direction
from game.food import Food
from game.game_state import GameState
from game.snake import Snake
from opponent.greedy import select_food_path


class GreedyFoodSelectionTests(unittest.TestCase):
    """Check how the opponent chooses between available food items."""

    def test_prefers_shorter_path_when_nearby_food_requires_a_detour(self) -> None:
        """Choose the food that takes fewer moves around occupied cells."""
        state = GameState(
            board=Board(3, 5),
            player=Snake([(1, 0), (1, 1), (1, 2)], Direction.UP),
            AI=Snake([(0, 1)], Direction.DOWN),
            foods=[Food((2, 1)), Food((0, 4))],
        )

        path = select_food_path(state)

        self.assertEqual(path, [(0, 1), (0, 2), (0, 3), (0, 4)])