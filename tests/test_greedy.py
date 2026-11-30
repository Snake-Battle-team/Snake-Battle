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

    def test_equal_paths_keep_the_first_food(self) -> None:
        """Choose the first food in the list when both take one move."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(0, 0)], Direction.RIGHT),
            AI=Snake([(1, 1)], Direction.UP),
            foods=[Food((2, 1)), Food((0, 1))],
        )

        self.assertEqual(select_food_path(state), [(1, 1), (2, 1)])

        state.foods.reverse()

        self.assertEqual(select_food_path(state), [(1, 1), (0, 1)])

    def test_unreachable_food_is_skipped(self) -> None:
        """Choose reachable food even when an unreachable target comes first."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(1, 0), (1, 1), (1, 2)], Direction.UP),
            AI=Snake([(0, 1)], Direction.UP),
            foods=[Food((2, 1)), Food((0, 0))],
        )

        self.assertEqual(select_food_path(state), [(0, 1), (0, 0)])

    def test_empty_food_list_returns_none(self) -> None:
        """Return None when there is no food to target."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(0, 0)], Direction.RIGHT),
            AI=Snake([(1, 1)], Direction.UP),
            foods=[],
        )

        self.assertIsNone(select_food_path(state))

    def test_no_reachable_food_returns_none(self) -> None:
        """Return None when every food item is behind a blocked column."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(1, 0), (1, 1), (1, 2)], Direction.UP),
            AI=Snake([(0, 1)], Direction.UP),
            foods=[Food((2, 0)), Food((2, 2))],
        )

        self.assertIsNone(select_food_path(state))