"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

from typing import Optional

from game.contracts import Position
from game.game_state import GameState
from opponent.bfs import find_shortest_path


def select_food_path(state: GameState) -> Optional[list[Position]]:
    """Choose a shortest reachable food path for the AI snake.

    Args:
        state (GameState): Current board, snakes, and food items.

    Returns:
        Optional[list[Position]]: A path from the AI head to the chosen
            food, including both endpoints. Returns None if no food is
            reachable. Equal-length paths keep the first food in state.foods.
    """
    start = state.AI.body[0]
    obstacles = set(state.player.body)
    obstacles.update(state.AI.body)

    best_path: Optional[list[Position]] = None

    for food in state.foods:
        path = find_shortest_path(state.board, start, food.position, obstacles)

        if path is None:
            continue

        if best_path is None or len(path) < len(best_path):
            best_path = path

    return best_path