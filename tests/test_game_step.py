"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

import unittest

from game.contracts import Direction, GameStatus
from game.food import Food
from game.game import Game


class GameStepTests(unittest.TestCase):
    """Check how the game resolves simultaneous snake movements."""

    def setUp(self) -> None:
        """Create a match before each test."""
        self.game = Game(8, 6)
        self.state = self.game.state

    def test_both_snakes_eat_different_foods(self) -> None:
        """Both snakes grow and score when reaching different foods."""
        self.state.player.body = [(2, 1), (1, 1)]
        self.state.AI.body = [(5, 4), (6, 4)]

        self.state.foods = [
            Food((3, 1)),
            Food((4, 4)),
            Food((0, 0)),
        ]

        self.game.start()
        self.game.step(Direction.RIGHT, Direction.LEFT)

        self.assertEqual(self.state.status, GameStatus.RUNNING)
        self.assertTrue(self.state.player.alive)
        self.assertTrue(self.state.AI.alive)

        self.assertEqual(self.state.player.score, 1)
        self.assertEqual(self.state.AI.score, 1)

        self.assertEqual(
            self.state.player.body,
            [(3, 1), (2, 1), (1, 1)],
        )
        self.assertEqual(
            self.state.AI.body,
            [(4, 4), (5, 4), (6, 4)],
        )

        food_positions = [
            food.position for food in self.state.foods
        ]

        self.assertNotIn((3, 1), food_positions)
        self.assertNotIn((4, 4), food_positions)
        self.assertIn((0, 0), food_positions)
        self.assertEqual(len(self.state.foods), 3)

    def test_both_snakes_reach_same_food(self) -> None:
        """Declare a draw without awarding points to either snake."""
        self.state.player.body = [(2, 2), (1, 2)]
        self.state.AI.body = [(4, 2), (5, 2)]

        self.state.foods = [
            Food((3, 2)),
            Food((0, 0)),
            Food((7, 5)),
        ]

        self.game.start()
        self.game.step(Direction.RIGHT, Direction.LEFT)

        self.assertEqual(self.state.status, GameStatus.DRAW)
        self.assertFalse(self.state.player.alive)
        self.assertFalse(self.state.AI.alive)

        self.assertEqual(self.state.player.score, 0)
        self.assertEqual(self.state.AI.score, 0)

        self.assertEqual(len(self.state.player.body), 2)
        self.assertEqual(len(self.state.AI.body), 2)

    def test_step_preserves_ready_match(self) -> None:
        """A ready match must not advance."""
        self.assert_step_preserves_state()

    def test_step_preserves_paused_match(self) -> None:
        """A paused match must not advance."""
        self.game.start()
        self.game.pause()

        self.assert_step_preserves_state()

    def test_step_preserves_finished_match(self) -> None:
        """A finished match must not advance."""
        for status in (
            GameStatus.PLAYER_WIN,
            GameStatus.AI_WIN,
            GameStatus.DRAW,
        ):
            with self.subTest(status=status):
                self.state.status = status
                self.assert_step_preserves_state()

    def assert_step_preserves_state(self) -> None:
        """Verify that an inactive match remains unchanged."""
        previous_status = self.state.status
        player_body = self.state.player.body.copy()
        ai_body = self.state.AI.body.copy()
        player_score = self.state.player.score
        ai_score = self.state.AI.score
        player_direction = self.state.player.direction
        ai_direction = self.state.AI.direction
        player_alive = self.state.player.alive
        ai_alive = self.state.AI.alive
        foods = self.state.foods.copy()

        self.game.step(Direction.DOWN, Direction.UP)

        self.assertIs(self.game.state, self.state)
        self.assertEqual(self.state.status, previous_status)
        self.assertEqual(self.state.player.body, player_body)
        self.assertEqual(self.state.AI.body, ai_body)
        self.assertEqual(self.state.player.score, player_score)
        self.assertEqual(self.state.AI.score, ai_score)
        self.assertEqual(self.state.player.direction, player_direction)
        self.assertEqual(self.state.AI.direction, ai_direction)
        self.assertEqual(self.state.player.alive, player_alive)
        self.assertEqual(self.state.AI.alive, ai_alive)
        self.assertEqual(self.state.foods, foods)


if __name__ == "__main__":
    unittest.main()