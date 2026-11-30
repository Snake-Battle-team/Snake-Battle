"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

from typing import Optional

from game.contracts import Direction, Position
from game.game_state import GameState
from opponent.fallback import choose_fallback_move
from opponent.greedy import select_food_path

def direction_between(start: Position, end: Position) -> Direction:
    """Return the direction of one step between two adjacent cells.

    Args:
        start (Position): Call where the step begins
        end (Position): Adjacent cell where the steps ends

    Returns:
        Direction: The direction that moves from star to end
    """    

    return Direction((end[0]-start[0], end[1]-start[1]))

def decide_move(state: GameState) -> Optional[Direction]:
    """Decide the direction the AI snake should take this turn.

    The AI follows the shortest path to the nearest reachable food (BFS to
    each food, then a greedy choice). If no food is reachable, it uses the
    fallback move. The state is only read, never changed.

    Args:
        state (GameState): Current board, snakes, and food items.

    Returns:
        Optional[Direction]: Direction of the next move, or None if the AI
        has no safe move. The caller decides what to do with None, for
        example keeping the current direction.
    """

    path = select_food_path(state)

    # path[0] is the AI head, so path[1] is the cell to move into
    if path is not None and len(path)>1:
        return direction_between(path[0], path[1])

    return choose_fallback_move(state)

