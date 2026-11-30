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
from game.contracts import Direction, GameStatus
from game.food import Food
from game.game import Game
from game.game_state import GameState
from game.snake import Snake
from opponent.ai import decide_move, direction_between
from opponent.fallback import choose_fallback_move


class DirectionBetweenTests(unittest.TestCase):
    """Check how a step between two cells becomes a Direction."""

    def test_converts_each_adjacent_step(self) -> None:
        """Return the matching Direction for the four neighbors."""
        self.assertEqual(direction_between((2, 2), (2, 1)), Direction.UP)
        self.assertEqual(direction_between((2, 2), (2, 3)), Direction.DOWN)
        self.assertEqual(direction_between((2, 2), (1, 2)), Direction.LEFT)
        self.assertEqual(direction_between((2, 2), (3, 2)), Direction.RIGHT)

    def test_rejects_cells_that_are_not_neighbors(self) -> None:
        """Raise ValueError when the cells are two steps apart."""
        with self.assertRaises(ValueError):
            direction_between((2, 2), (4, 2))


class DecideMoveTests(unittest.TestCase):
    """Check the direction the AI chooses on a single turn."""

    def test_moves_straight_toward_the_food(self) -> None:
        """Choose up when the food is straight ahead."""
        state = GameState(
            board=Board(5, 5),
            player=Snake([(0, 0)], Direction.RIGHT),
            AI=Snake([(2, 2), (2, 3)], Direction.UP),
            foods=[Food((2, 0))],
        )

        self.assertEqual(decide_move(state), Direction.UP)

    def test_turns_toward_food_on_the_side(self) -> None:
        """Choose right when the food is to the right of the head."""
        state = GameState(
            board=Board(5, 5),
            player=Snake([(0, 0)], Direction.RIGHT),
            AI=Snake([(2, 2), (2, 3)], Direction.UP),
            foods=[Food((4, 2))],
        )

        self.assertEqual(decide_move(state), Direction.RIGHT)

    def test_does_not_reverse_when_the_food_is_behind(self) -> None:
        """Go around the body instead of entering the neck."""
        state = GameState(
            board=Board(5, 5),
            player=Snake([(3, 2)], Direction.RIGHT),
            AI=Snake([(2, 2), (2, 3)], Direction.UP),
            foods=[Food((2, 4))],
        )

        self.assertEqual(decide_move(state), Direction.LEFT)

    def test_uses_the_fallback_when_no_food_is_reachable(self) -> None:
        """Return the fallback move when there is no food on the board."""
        state = GameState(
            board=Board(5, 5),
            player=Snake([(2, 1)], Direction.RIGHT),
            AI=Snake([(2, 2), (2, 3)], Direction.UP),
            foods=[],
        )

        self.assertEqual(decide_move(state), choose_fallback_move(state))
        self.assertEqual(decide_move(state), Direction.LEFT)

    def test_returns_none_when_the_snake_is_trapped(self) -> None:
        """Return None when there is neither a path nor a fallback move."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(1, 0)], Direction.LEFT),
            AI=Snake([(0, 0), (0, 1)], Direction.UP),
            foods=[Food((2, 2))],
        )

        self.assertIsNone(decide_move(state))

    def test_asking_for_a_decision_keeps_the_state(self) -> None:
        """Leave bodies, directions, food, scores and status unchanged."""
        state = GameState(
            board=Board(5, 5),
            player=Snake([(0, 0), (0, 1)], Direction.RIGHT),
            AI=Snake([(2, 2), (1, 2)], Direction.RIGHT),
            foods=[Food((4, 2)), Food((2, 0))],
            status=GameStatus.RUNNING,
        )

        def snapshot() -> tuple:
            return (
                list(state.player.body),
                state.player.direction,
                state.player.score,
                list(state.AI.body),
                state.AI.direction,
                state.AI.score,
                [food.position for food in state.foods],
                state.status,
            )

        before = snapshot()
        decide_move(state)

        self.assertEqual(snapshot(), before)


class AiGameIntegrationTests(unittest.TestCase):
    """Check the AI decisions together with Game.step on a 6x5 board."""

    def setUp(self) -> None:
        """Create a running match with the default starting snakes."""
        self.game = Game(6, 5)
        self.game.start()

    def test_ai_chooses_again_when_the_food_changes(self) -> None:
        """Go up toward the first food, then turn left toward a new one."""
        self.game.state.foods = [Food((4, 1))]
        first = decide_move(self.game.state)
        self.game.step(Direction.RIGHT, first)

        self.game.state.foods = [Food((1, 3))]
        second = decide_move(self.game.state)

        self.assertEqual(first, Direction.UP)
        self.assertEqual(second, Direction.LEFT)

    def test_ai_chooses_again_when_an_obstacle_appears(self) -> None:
        """Detour to the left once the player's body blocks the way up."""
        self.game.state.foods = [Food((4, 1))]
        first = decide_move(self.game.state)
        self.game.step(Direction.RIGHT, first)

        self.game.state.foods = [Food((4, 1))]
        self.game.state.player.body = [(4, 2), (5, 2)]
        second = decide_move(self.game.state)

        self.assertEqual(first, Direction.UP)
        self.assertEqual(second, Direction.LEFT)

    def test_ai_reaches_and_eats_the_food(self) -> None:
        """Follow the decisions for three turns until the food is eaten."""
        for _ in range(3):
            self.game.state.foods = [Food((4, 1))]
            direction = decide_move(self.game.state)
            self.game.step(Direction.RIGHT, direction)

        self.assertEqual(self.game.state.AI.score, 1)
        self.assertEqual(len(self.game.state.AI.body), 3)
        self.assertEqual(self.game.state.status, GameStatus.RUNNING)


if __name__ == "__main__":
    unittest.main()