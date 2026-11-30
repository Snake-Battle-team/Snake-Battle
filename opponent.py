"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from game import Board, Direction, GameState, Position

@dataclass
class _Node:
    """Store one board position and a link to the next node.

    Attributes:
        position (Position): Board cell stored in this node.
        next (Optional[_Node]): Next node in the queue, if one exists.
    """

    position: Position
    next: Optional[_Node] = None


class Queue:
    """Store board positions in first-in, first-out order.

    Attributes:
        _front (Optional[_Node]): First node to remove.
        _rear (Optional[_Node]): Most recently added node.
    """

    def __init__(self) -> None:
        """Create an empty queue."""
        self._front: Optional[_Node] = None
        self._rear: Optional[_Node] = None

    def is_empty(self) -> bool:
        """Check whether the queue contains any positions.

        Returns:
            bool: True if the queue is empty.
        """
        return self._front is None

    def enqueue(self, position: Position) -> None:
        """Add a board position to the rear of the queue.

        Args:
            position (Position): Board cell to add.
        """
        node = _Node(position)

        if self._rear is None:
            self._front = node
        else:
            self._rear.next = node

        self._rear = node

    def dequeue(self) -> Position:
        """Remove and return the position at the front of the queue.

        Returns:
            Position: The earliest position still in the queue.

        Raises:
            IndexError: If the queue is empty.
        """
        node = self._front
        if node is None:
            raise IndexError("Cannot dequeue from an empty queue.")

        self._front = node.next
        if self._front is None:
            self._rear = None

        return node.position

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
