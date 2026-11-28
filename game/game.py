"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

from game.board import Board
from game.collisions import resolve_collisions
from game.contracts import Direction, GameStatus
from game.food_spawning import replenish_food
from game.game_state import GameState
from game.snake import Snake


class Game:
    """Manage the state and controls of a Snake Battle match.

    Attributes:
        width (int): Width of the board.
        height (int): Height of the board.
        state (GameState): Current state of the match.
    """

    def __init__(self, width: int, height: int) -> None:
        """Initialize a new match.

        Args:
            width (int): Width of the board.
            height (int): Height of the board.
        """
        if width < 4 or height < 2:
            raise ValueError("Board is too small for two snakes.")

        self.width = width
        self.height = height
        self.state = self._create_match()

    def _create_match(self) -> GameState:
        """Create the initial board, snakes, and food."""
        board = Board(self.width, self.height)

        player = Snake([(1, 0), (0, 0)], Direction.RIGHT)

        opponent = Snake(
            [
                (self.width - 2, self.height - 1),
                (self.width - 1, self.height - 1),
            ],
            Direction.LEFT,
        )

        state = GameState(
            board=board,
            player=player,
            AI=opponent,
            foods=[],
        )

        replenish_food(state)

        return state

    def start(self) -> None:
        """Change a ready match to RUNNING."""
        if self.state.status == GameStatus.READY:
            self.state.status = GameStatus.RUNNING

    def pause(self) -> None:
        """Pause the match if it is running."""
        if self.state.status == GameStatus.RUNNING:
            self.state.status = GameStatus.PAUSE

    def resume(self) -> None:
        """Resume a paused match without changing its components."""
        if self.state.status == GameStatus.PAUSE:
            self.state.status = GameStatus.RUNNING

    def restart(self) -> None:
        """Create a new match with the initial state."""
        self.state = self._create_match()

    def step(
        self,
        player_direction: Direction,
        ai_direction: Direction,
    ) -> None:
        """Resolve one simultaneous turn of both snakes."""
        if self.state.status != GameStatus.RUNNING:
            return

        player = self.state.player
        ai = self.state.AI

        player_direction, player_head = player.plan_move(player_direction)
        ai_direction, ai_head = ai.plan_move(ai_direction)

        food_positions = [food.position for food in self.state.foods]

        player_eats = player_head in food_positions
        ai_eats = ai_head in food_positions

        player_body = player.project_body(player_head, player_eats)
        ai_body = ai.project_body(ai_head, ai_eats)

        result = resolve_collisions(
            self.state.board,
            player_body,
            ai_body,
        )

        player.alive = result in (
            GameStatus.RUNNING,
            GameStatus.PLAYER_WIN,
        )

        ai.alive = result in (
            GameStatus.RUNNING,
            GameStatus.AI_WIN,
        )

        consumed_food = []

        if player.alive:
            player.body = player_body
            player.direction = player_direction

            if player_eats:
                player.score += 1
                consumed_food.append(player_head)

        if ai.alive:
            ai.body = ai_body
            ai.direction = ai_direction

            if ai_eats:
                ai.score += 1
                consumed_food.append(ai_head)

        self.state.foods = [
            food for food in self.state.foods
            if food.position not in consumed_food
        ]

        self.state.status = result

        replenish_food(self.state)