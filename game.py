"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

from enum import Enum
from typing import Tuple
from random import sample


Position = Tuple[int, int]


class Direction(Enum):
    """Describe how the snake's head moves one cell on the board.

    Moving left or right changes the column.
    Moving up or down changes the row.
    """

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class GameStatus(Enum):
    """Represent the current stage or final result of a match.

    READY means the match is waiting to start. During RUNNING, both
    snakes can move. PAUSE suspends movement until play resumes.

    PLAYER_WIN and AI_WIN identify the surviving snake. DRAW means
    both snakes were eliminated during the same turn.
    """
    
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSE = "PAUSE"
    PLAYER_WIN = "PLAYER_WIN"
    AI_WIN = "AI_WIN"
    DRAW = "DRAW"

class Board:
    """Represent the rectangular grid where the snakes move.

    Attributes:
        width (int): Number of columns on the board.
        height (int): Number of rows on the board.
    """

    def __init__(self, width: int, height: int):
        """Create a board with the given dimensions.

        Args:
            width (int): Number of columns.
            height (int): Number of rows.

        Raises:
            ValueError: If either dimension is zero or negative.
        """
        if width <= 0 or height <= 0:
            raise ValueError(
                "Board dimensions must be positive."
            )

        self.width = width
        self.height = height

    def is_inside(self, position: Position) -> bool:
        """Check whether a cell is within the board boundaries.

        Args:
            position (Position): Cell coordinates as (x, y), where x is
                the column and y is the row. Both start at zero.

        Returns:
            bool: True if x is between 0 and width - 1 and y is between
                0 and height - 1, inclusive. Otherwise, False.
        """
        x, y = position

        return (
            0 <= x < self.width
            and 0 <= y < self.height
        )

class Food:
    """Represent a single food item on the board.

    Attributes:
        position (Position): Cell occupied by the food item.
    """
    def __init__(self, position: Position):
        """Place the food item at the given coordinates.

        Args:
            position (Position): Board cell as a (column, row) pair.
        """
        self.position = position

class Snake:
    """Represent the current state of a player or AI snake.

    Attributes:
        body (list[Position]): Board cells occupied by the snake, ordered
            from head to tail. The head is at index 0.
        direction (Direction): Current direction of movement on the board.
        score (int): Points earned by eating food during the match.
        alive (bool): True while the snake is still active in the match.
    """

    def __init__(
        self,
        body: list[Position],
        direction: Direction,
        score: int = 0,
        alive: bool = True,
    ) -> None:
        """Initialize the snake with its body and direction of movement.

        Args:
            body (list[Position]): Initial segment positions, starting
                with the head and ending with the tail.
            direction (Direction): Initial direction of movement.
            score (int): Initial score. Defaults to 0.
            alive (bool): Whether the snake starts active. Defaults to True.

        Raises:
            ValueError: If the body has no segments.
        """
        if not body:
            raise ValueError("A snake must have at least one segment.")

        self.body = body.copy()
        self.direction = direction
        self.score = score
        self.alive = alive

    def plan_move(self, requested_direction: Direction) -> tuple[Direction, Position]:
        """Calculate the direction and next head position for one game step.

        Both snakes can plan their moves from the same board state before
        either body is updated.

        Args:
            requested_direction (Direction): Direction requested for this
                step. Pass the current direction to keep moving forward.

        Returns:
            tuple[Direction, Position]: The effective direction and the next
                head position. If the requested move would enter the neck,
                the snake continues in its current direction.
        """
        head_x, head_y = self.body[0]
        direction = requested_direction
        dx, dy = direction.value
        next_head = (head_x + dx, head_y + dy)

        if len(self.body) > 1 and next_head == self.body[1]:
            direction = self.direction
            dx, dy = direction.value
            next_head = (head_x + dx, head_y + dy)

        return direction, next_head

    def project_body(self, next_head: Position, grow: bool = False) -> list[Position]:
        """Calculate the cells the snake would occupy after one move.

        Args:
            next_head (Position): Head position returned by plan_move().
            grow (bool): Whether the tail stays in place during this move.
                Defaults to False.

        Returns:
            list[Position]: A new list of segments in head-to-tail order.
                The snake's current body remains unchanged.
        """
        projected = [next_head]
        projected.extend(self.body)
        if not grow:
            projected.pop()
        return projected

class GameState:
    """Store the shared state of a Snake Battle match.

    Attributes:
        board (Board): Grid where the match takes place.
        player (Snake): Snake controlled by the player.
        AI (Snake): Snake controlled by the opponent algorithm.
        foods (list[Food]): Food items currently on the board.
        status (GameStatus): Current match status.
    """

    def __init__(
        self,
        board: Board,
        player: Snake,
        AI: Snake,
        foods: list[Food],
        status: GameStatus = GameStatus.READY,
    ) -> None:
        """Initialize the state of a match.

        Args:
            board (Board): Board used by both snakes.
            player (Snake): Player-controlled snake.
            AI (Snake): AI-controlled snake.
            foods (list[Food]): Food items present at the start of this state.
            status (GameStatus): Match status. Defaults to READY.
        """
        self.board = board
        self.player = player
        self.AI = AI
        self.foods = foods
        self.status = status

def resolve_collisions(
    board: Board,
    player_body: list[Position],
    ai_body: list[Position],
) -> GameStatus:
    """Determine the match outcome from both snakes' projected bodies.

    Args:
        board (Board): Grid used to check whether a head is in bounds.
        player_body (list[Position]): Projected player segments, head first.
        ai_body (list[Position]): Projected opponent segments, head first.

    Returns:
        GameStatus: RUNNING if both survive, PLAYER_WIN or AI_WIN if one
            survives, or DRAW if both are eliminated during the same step.
    """
    player_head = player_body[0]
    ai_head = ai_body[0]

    if player_head == ai_head:
        return GameStatus.DRAW

    player_hit = (
        not board.is_inside(player_head)
        or player_head in player_body[1:]
        or player_head in ai_body[1:]
    )
    ai_hit = (
        not board.is_inside(ai_head)
        or ai_head in ai_body[1:]
        or ai_head in player_body[1:]
    )

    if player_hit and ai_hit:
        return GameStatus.DRAW
    if player_hit:
        return GameStatus.AI_WIN
    if ai_hit:
        return GameStatus.PLAYER_WIN
    return GameStatus.RUNNING

MAX_FOODS = 3


def replenish_food(state: GameState) -> None:
    """Add food on free cells until the board holds up to three items.

    Args:
        state (GameState): Current match state. New food is appended to
            its food list, preserving the positions of existing items.
    """
    missing = MAX_FOODS - len(state.foods)
    if missing <= 0:
        return

    occupied = set(state.player.body)
    occupied.update(state.AI.body)
    occupied.update(food.position for food in state.foods)

    free_cells = [
        (x, y)
        for y in range(state.board.height)
        for x in range(state.board.width)
        if (x, y) not in occupied
    ]

    count = min(missing, len(free_cells))
    for position in sample(free_cells, count):
        state.foods.append(Food(position))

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