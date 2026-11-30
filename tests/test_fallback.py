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
from game.game_state import GameState
from game.snake import Snake
from opponent.fallback import choose_fallback_move


class FallbackMoveTests(unittest.TestCase):
    """Check which move the AI picks when no food is reachable."""

    def test_returns_the_only_free_direction(self) -> None:
        """Choose right when up and left are blocked and down is the neck."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(1, 0), (0, 0), (0, 1)], Direction.RIGHT),
            AI=Snake([(1, 1), (1, 2)], Direction.UP),
            foods=[],
        )

        self.assertEqual(choose_fallback_move(state), Direction.RIGHT)

    def test_prefers_up_when_several_moves_are_free(self) -> None:
        """Follow the up, down, left, right order when many moves work."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(0, 0)], Direction.RIGHT),
            AI=Snake([(1, 1), (1, 2)], Direction.UP),
            foods=[],
        )

        self.assertEqual(choose_fallback_move(state), Direction.UP)

    def test_moves_to_the_next_free_direction_when_up_is_blocked(self) -> None:
        """Skip an occupied up cell and choose left before right."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(1, 0)], Direction.RIGHT),
            AI=Snake([(1, 1), (1, 2)], Direction.UP),
            foods=[],
        )

        self.assertEqual(choose_fallback_move(state), Direction.LEFT)

    def test_skips_directions_that_leave_the_board(self) -> None:
        """Do not choose up when the head is on the top row."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(2, 2)], Direction.LEFT),
            AI=Snake([(1, 0), (1, 1)], Direction.UP),
            foods=[],
        )

        self.assertEqual(choose_fallback_move(state), Direction.LEFT)

    def test_avoids_its_own_body(self) -> None:
        """Skip a free-looking cell that belongs to the AI's own body."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(1, 0)], Direction.RIGHT),
            AI=Snake([(1, 1), (1, 2), (0, 2), (0, 1)], Direction.UP),
            foods=[],
        )

        self.assertEqual(choose_fallback_move(state), Direction.RIGHT)

    def test_never_chooses_the_reverse_direction(self) -> None:
        """Return None when the only free cell is straight behind the head."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(0, 1), (0, 0), (1, 0), (2, 0), (2, 1)], Direction.DOWN),
            AI=Snake([(1, 1)], Direction.UP),
            foods=[],
        )

        self.assertIsNone(choose_fallback_move(state))

    def test_returns_none_when_the_snake_is_trapped(self) -> None:
        """Return None when every neighbor is outside, occupied or reverse."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(1, 0)], Direction.LEFT),
            AI=Snake([(0, 0), (0, 1)], Direction.UP),
            foods=[],
        )

        self.assertIsNone(choose_fallback_move(state))


if __name__ == "__main__":
    unittest.main()