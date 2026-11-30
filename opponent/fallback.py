"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

from typing import Optional

from game.contracts import Direction
from game.game_state import GameState


def choose_fallback_move(state: GameState) -> Optional[Direction]:
    """Choose a move for the AI when no food is reachable.

    Check up, down, left, and right in that order. Skip the reverse
    direction and any cell occupied by either snake, including its tail.

    Args:
        state (GameState): Current board and positions of both snakes.

    Returns:
        Optional[Direction]: The first allowed direction leading to a free
            cell inside the board, or None if there is no such move.
    """
    head_x, head_y = state.AI.body[0]
    current_x, current_y = state.AI.direction.value
    reverse_direction = Direction((-current_x, -current_y))

    occupied = set(state.player.body)
    occupied.update(state.AI.body)

    for direction in (Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT):
        if direction == reverse_direction:
            continue

        step_x, step_y = direction.value
        next_cell = (head_x + step_x, head_y + step_y)

        if state.board.is_inside(next_cell) and next_cell not in occupied:
            return direction

    return None