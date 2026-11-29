"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

from typing import Optional

from game.board import Board
from game.contracts import Direction, Position
from opponent.queue import Queue


def find_shortest_path(
    board: Board,
    start: Position,
    target: Position,
    obstacles: set[Position],
) -> Optional[list[Position]]:
    """Find a shortest path between two cells using breadth-first search.

    Args:
        board (Board): Grid that defines the search boundaries.
        start (Position): Current position of the AI head.
        target (Position): Cell the AI wants to reach.
        obstacles (set[Position]): Cells occupied by either snake. The
            search can start at the AI head even though it occupies a cell.

    Returns:
        Optional[list[Position]]: Path from start to target, including
            both endpoints, or None if the target cannot be reached.

    Complexity:
        For a board with N cells, the search takes O(N) time and O(N)
        extra space. Each cell enters the queue at most once and has
        at most four neighbors.
    """
    if not board.is_inside(start) or not board.is_inside(target):
        return None

    queue = Queue()
    queue.enqueue(start)
    parent: dict[Position, Optional[Position]] = {start: None}

    while not queue.is_empty():
        current = queue.dequeue()

        if current == target:
            return _reconstruct_path(parent, target)

        x, y = current
        for direction in Direction:
            dx, dy = direction.value
            neighbor = (x + dx, y + dy)

            if not board.is_inside(neighbor):
                continue
            if neighbor in obstacles or neighbor in parent:
                continue

            parent[neighbor] = current
            queue.enqueue(neighbor)

    return None


def _reconstruct_path(
    parent: dict[Position, Optional[Position]],
    target: Position,
) -> list[Position]:
    """Trace the discovered path backward and return it in movement order.

    Args:
        parent: Predecessor of each discovered cell. The start has none.
        target (Position): Final cell reached by the search.

    Returns:
        list[Position]: Ordered cells from the start to the target.
    """
    path = []
    current: Optional[Position] = target

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()
    return path