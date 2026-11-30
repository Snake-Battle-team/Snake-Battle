"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

import unittest

from game import (
    Board,
    Direction,
    Food,
    Game,
    GameState,
    GameStatus,
    Snake,
    replenish_food,
    resolve_collisions,
)
from opponent import (
    Queue,
    choose_fallback_move,
    decide_move,
    direction_between,
    find_shortest_path,
    select_food_path,
)

class SnakeMovementTests(unittest.TestCase):
    """Check how a snake plans its next move on the board."""

    def setUp(self) -> None:
        """Create a two-segment snake facing right before each test."""
        self.snake = Snake([(3, 2), (2, 2)], Direction.RIGHT)

    def test_forward_move_advances_one_cell(self) -> None:
        """Continuing right places the next head one cell to the right."""
        move = self.snake.plan_move(Direction.RIGHT)

        self.assertEqual(move, (Direction.RIGHT, (4, 2)))

    def test_turn_updates_both_direction_and_position_in_the_plan(self) -> None:
        """Turning up decreases the head's y coordinate by one."""
        move = self.snake.plan_move(Direction.UP)

        self.assertEqual(move, (Direction.UP, (3, 1)))

    def test_turn_into_neck_keeps_current_direction(self) -> None:
        """A request to enter the neck makes the snake continue forward."""
        move = self.snake.plan_move(Direction.LEFT)

        self.assertEqual(move, (Direction.RIGHT, (4, 2)))

    def test_single_segment_snake_can_reverse(self) -> None:
        """A snake with no neck can move into the cell behind its head."""
        snake = Snake([(3, 2)], Direction.RIGHT)

        move = snake.plan_move(Direction.LEFT)

        self.assertEqual(move, (Direction.LEFT, (2, 2)))

    def test_planning_preserves_body_and_direction(self) -> None:
        """The body and direction stay unchanged until the move is applied."""
        self.snake.plan_move(Direction.DOWN)

        self.assertEqual(self.snake.body, [(3, 2), (2, 2)])
        self.assertEqual(self.snake.direction, Direction.RIGHT)

    def test_normal_move_releases_the_tail(self) -> None:
        """A normal move releases the tail and preserves the original body."""
        projected = self.snake.project_body((4, 2))

        self.assertEqual(projected, [(4, 2), (3, 2)])
        self.assertEqual(self.snake.body, [(3, 2), (2, 2)])

    def test_growth_keeps_the_tail(self) -> None:
        """A growing move keeps the tail and preserves the original body."""
        projected = self.snake.project_body((4, 2), grow=True)

        self.assertEqual(projected, [(4, 2), (3, 2), (2, 2)])
        self.assertEqual(self.snake.body, [(3, 2), (2, 2)])

class GameLifecycleTests(unittest.TestCase):
    """Check how a match starts, pauses, resumes, and restarts."""

    def setUp(self) -> None:
        """Create a new match before each test."""
        self.game = Game(8, 6)

    def test_new_match_starts_ready(self) -> None:
        """A new match starts with both snakes alive and zero scores."""
        state = self.game.state

        self.assertEqual(state.status, GameStatus.READY)
        self.assertEqual(state.player.score, 0)
        self.assertEqual(state.AI.score, 0)
        self.assertTrue(state.player.alive)
        self.assertTrue(state.AI.alive)

        self.assert_valid_positions()

    def test_start_changes_status_to_running(self) -> None:
        """Starting a ready match changes its status to RUNNING."""
        self.game.start()

        self.assertEqual(self.game.state.status, GameStatus.RUNNING)

    def test_pause_changes_status_to_pause(self) -> None:
        """A running match can be paused."""
        self.game.start()
        self.game.pause()

        self.assertEqual(self.game.state.status, GameStatus.PAUSE)

    def test_resume_preserves_match_state(self) -> None:
        """Resuming preserves the snakes, scores, and food."""
        self.game.start()

        state = self.game.state
        state.player.score = 2
        state.AI.score = 1

        player_body = state.player.body.copy()
        opponent_body = state.AI.body.copy()
        food_positions = [food.position for food in state.foods]

        self.game.pause()
        self.game.resume()

        self.assertIs(self.game.state, state)
        self.assertEqual(state.status, GameStatus.RUNNING)
        self.assertEqual(state.player.score, 2)
        self.assertEqual(state.AI.score, 1)
        self.assertEqual(state.player.body, player_body)
        self.assertEqual(state.AI.body, opponent_body)
        self.assertEqual(
            [food.position for food in state.foods],
            food_positions,
        )

    def test_restart_creates_a_new_match(self) -> None:
        """Restarting a finished match resets its components."""
        old_state = self.game.state

        old_state.status = GameStatus.PLAYER_WIN
        old_state.player.score = 5
        old_state.AI.score = 2
        old_state.AI.alive = False

        self.game.restart()

        state = self.game.state

        self.assertIsNot(state, old_state)
        self.assertIsNot(state.player, old_state.player)
        self.assertIsNot(state.AI, old_state.AI)
        self.assertIsNot(state.foods, old_state.foods)
        self.assertEqual(state.status, GameStatus.READY)
        self.assertEqual(state.player.score, 0)
        self.assertEqual(state.AI.score, 0)
        self.assertTrue(state.player.alive)
        self.assertTrue(state.AI.alive)

        self.assert_valid_positions()

    def test_invalid_transitions_preserve_status(self) -> None:
        """Invalid actions do not change the match status."""
        self.game.pause()
        self.game.resume()

        self.assertEqual(self.game.state.status, GameStatus.READY)

        self.game.state.status = GameStatus.DRAW
        self.game.start()

        self.assertEqual(self.game.state.status, GameStatus.DRAW)

    def assert_valid_positions(self) -> None:
        """Check that snakes and food occupy separate valid cells."""
        state = self.game.state

        positions = (
            state.player.body
            + state.AI.body
            + [food.position for food in state.foods]
        )

        self.assertEqual(len(state.foods), 3)
        self.assertEqual(len(positions), len(set(positions)))

        for position in positions:
            self.assertTrue(state.board.is_inside(position))

class GameStateTests(unittest.TestCase):
    """Check how the board, snakes, food, and status are stored together."""

    def test_new_match_exposes_its_components_and_starts_ready(self) -> None:
        """A new match exposes the supplied game objects and defaults to READY."""
        board = Board(8, 6)
        player = Snake([(1, 1), (0, 1)], Direction.RIGHT)
        opponent = Snake([(6, 4), (7, 4)], Direction.LEFT)
        foods = [Food((3, 1)), Food((4, 3)), Food((2, 5))]

        state = GameState(board=board, player=player, AI=opponent, foods=foods)

        self.assertIs(state.board, board)
        self.assertIs(state.player, player)
        self.assertIs(state.AI, opponent)
        self.assertEqual(state.foods, foods)
        self.assertEqual(state.status, GameStatus.READY)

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

class CollisionTests(unittest.TestCase):
    """Check the match outcome after both snakes plan their moves."""

    def setUp(self) -> None:
        """Create a five-by-five board for each collision scenario."""
        self.board = Board(5, 5)

    def test_both_snakes_survive_a_clear_move(self) -> None:
        """Keep the match running when both heads reach free cells."""
        player_body = [(1, 1), (0, 1)]
        ai_body = [(3, 3), (4, 3)]

        result = resolve_collisions(self.board, player_body, ai_body)

        self.assertEqual(result, GameStatus.RUNNING)

    def test_player_leaves_the_board(self) -> None:
        """Award the win to the AI when the player crosses the right edge."""
        player_body = [(5, 1), (4, 1)]
        ai_body = [(2, 3), (3, 3)]

        result = resolve_collisions(self.board, player_body, ai_body)

        self.assertEqual(result, GameStatus.AI_WIN)

    def test_ai_hits_its_own_body(self) -> None:
        """Award the win to the player when the AI runs into itself."""
        player_body = [(0, 0), (1, 0)]
        ai_body = [(2, 2), (2, 3), (3, 3), (3, 2), (2, 2)]

        result = resolve_collisions(self.board, player_body, ai_body)

        self.assertEqual(result, GameStatus.PLAYER_WIN)

    def test_player_hits_the_opponents_body(self) -> None:
        """Award the win to the AI when the player hits an opponent segment."""
        player_body = [(2, 2), (2, 1)]
        ai_body = [(3, 2), (2, 2), (1, 2)]

        result = resolve_collisions(self.board, player_body, ai_body)

        self.assertEqual(result, GameStatus.AI_WIN)

    def test_both_heads_reach_the_same_cell(self) -> None:
        """Declare a draw when both heads reach the same cell."""
        player_body = [(2, 2), (1, 2)]
        ai_body = [(2, 2), (3, 2), (4, 2)]

        result = resolve_collisions(self.board, player_body, ai_body)

        self.assertEqual(result, GameStatus.DRAW)

    def test_both_snakes_hit_different_obstacles(self) -> None:
        """Declare a draw when both snakes crash separately in one step."""
        player_body = [(5, 1), (4, 1)]
        ai_body = [(2, 2), (2, 3), (3, 3), (3, 2), (2, 2)]

        result = resolve_collisions(self.board, player_body, ai_body)

        self.assertEqual(result, GameStatus.DRAW)

    def test_player_enters_cell_released_by_opponents_tail(self) -> None:
        """Keep the match running when the opponent's tail leaves the cell."""
        player_body = [(2, 2), (2, 1)]
        ai_body = [(4, 2), (3, 2)]

        result = resolve_collisions(self.board, player_body, ai_body)

        self.assertEqual(result, GameStatus.RUNNING)

    def test_player_hits_opponents_tail_when_it_stays_in_place(self) -> None:
        """Award the win to the AI when growth keeps its tail in the cell."""
        player_body = [(2, 2), (2, 1)]
        ai_body = [(4, 2), (3, 2), (2, 2)]

        result = resolve_collisions(self.board, player_body, ai_body)

        self.assertEqual(result, GameStatus.AI_WIN)

class FoodSpawningTests(unittest.TestCase):
    """Check where food is placed on the board."""

    def setUp(self) -> None:
        """Start each test with two snakes and an empty food list."""
        self.state = GameState(
            board=Board(4, 2),
            player=Snake([(1, 0), (0, 0)], Direction.RIGHT),
            AI=Snake([(2, 0), (3, 0)], Direction.LEFT),
            foods=[],
        )

    def test_initial_food_uses_three_distinct_free_cells(self) -> None:
        """Place three food items inside the board and clear of both snakes."""
        replenish_food(self.state)

        positions = {food.position for food in self.state.foods}
        occupied = set(self.state.player.body + self.state.AI.body)

        self.assertEqual(len(self.state.foods), 3)
        self.assertEqual(len(positions), 3)
        self.assertTrue(positions.isdisjoint(occupied))
        for position in positions:
            self.assertTrue(self.state.board.is_inside(position))

    def test_replenishment_preserves_remaining_food(self) -> None:
        """Keep the two remaining food items and add one on a free cell."""
        self.state.foods = [Food((0, 1)), Food((1, 1))]

        replenish_food(self.state)

        positions = {food.position for food in self.state.foods}
        self.assertEqual(len(self.state.foods), 3)
        self.assertIn((0, 1), positions)
        self.assertIn((1, 1), positions)
        self.assertEqual(len(positions & {(2, 1), (3, 1)}), 1)

    def test_single_free_cell_receives_one_food_item(self) -> None:
        """Place one food item when only one cell is free."""
        self.state.board = Board(5, 1)

        replenish_food(self.state)

        positions = [food.position for food in self.state.foods]
        self.assertEqual(positions, [(4, 0)])

    def test_full_board_adds_no_food(self) -> None:
        """Leave the food list empty when the snakes occupy every cell."""
        self.state.board = Board(4, 1)

        replenish_food(self.state)

        self.assertEqual(self.state.foods, [])

class QueueTests(unittest.TestCase):
    """Check the FIFO operations used by the opponent's search."""

    def setUp(self) -> None:
        """Start each test with an empty queue."""
        self.queue = Queue()

    def test_interleaved_operations_preserve_fifo_order(self) -> None:
        """Process waiting positions before positions discovered later."""
        self.queue.enqueue((1, 0))
        self.queue.enqueue((0, 1))

        self.assertEqual(self.queue.dequeue(), (1, 0))
        self.queue.enqueue((2, 0))

        self.assertEqual(self.queue.dequeue(), (0, 1))
        self.assertEqual(self.queue.dequeue(), (2, 0))
        self.assertTrue(self.queue.is_empty())

    def test_dequeue_from_empty_queue_raises_index_error(self) -> None:
        """Signal that there is no position to remove."""
        self.assertTrue(self.queue.is_empty())

        with self.assertRaises(IndexError):
            self.queue.dequeue()

    def test_queue_can_be_reused_after_removing_last_position(self) -> None:
        """Accept a new position after the queue has been emptied."""
        self.queue.enqueue((3, 1))
        self.assertEqual(self.queue.dequeue(), (3, 1))
        self.assertTrue(self.queue.is_empty())

        self.queue.enqueue((4, 1))

        self.assertFalse(self.queue.is_empty())
        self.assertEqual(self.queue.dequeue(), (4, 1))
        self.assertTrue(self.queue.is_empty())

class BreadthFirstSearchTests(unittest.TestCase):
    """Check shortest paths on a board with occupied cells."""

    def test_direct_route_includes_start_and_target(self) -> None:
        """Follow a clear row from the AI head to the target."""
        board = Board(4, 2)
        start = (0, 0)
        target = (3, 0)

        path = find_shortest_path(board, start, target, {start})

        self.assertEqual(path, [(0, 0), (1, 0), (2, 0), (3, 0)])

    def test_path_goes_around_a_blocked_cell(self) -> None:
        """Use the shortest detour when a body blocks the direct route."""
        board = Board(3, 2)
        start = (0, 0)
        target = (2, 0)
        obstacles = {start, (1, 0)}

        path = find_shortest_path(board, start, target, obstacles)

        self.assertEqual(path, [(0, 0), (0, 1), (1, 1), (2, 1), (2, 0)])

    def test_unreachable_target_returns_none(self) -> None:
        """Return None when occupied cells separate the head from the food."""
        board = Board(3, 2)
        start = (0, 0)
        target = (2, 0)
        obstacles = {start, (1, 0), (1, 1)}

        path = find_shortest_path(board, start, target, obstacles)

        self.assertIsNone(path)

    def test_start_at_target_returns_a_single_cell(self) -> None:
        """Return a path of zero moves when the head is already at the target."""
        board = Board(3, 2)
        start = (1, 0)

        path = find_shortest_path(board, start, start, {start})

        self.assertEqual(path, [start])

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

class GreedyFoodSelectionTests(unittest.TestCase):
    """Check how the opponent chooses between available food items."""

    def test_prefers_shorter_path_when_nearby_food_requires_a_detour(self) -> None:
        """Choose the food that takes fewer moves around occupied cells."""
        state = GameState(
            board=Board(3, 5),
            player=Snake([(1, 0), (1, 1), (1, 2)], Direction.UP),
            AI=Snake([(0, 1)], Direction.DOWN),
            foods=[Food((2, 1)), Food((0, 4))],
        )

        path = select_food_path(state)

        self.assertEqual(path, [(0, 1), (0, 2), (0, 3), (0, 4)])

    def test_equal_paths_keep_the_first_food(self) -> None:
        """Choose the first food in the list when both take one move."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(0, 0)], Direction.RIGHT),
            AI=Snake([(1, 1)], Direction.UP),
            foods=[Food((2, 1)), Food((0, 1))],
        )

        self.assertEqual(select_food_path(state), [(1, 1), (2, 1)])

        state.foods.reverse()

        self.assertEqual(select_food_path(state), [(1, 1), (0, 1)])

    def test_unreachable_food_is_skipped(self) -> None:
        """Choose reachable food even when an unreachable target comes first."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(1, 0), (1, 1), (1, 2)], Direction.UP),
            AI=Snake([(0, 1)], Direction.UP),
            foods=[Food((2, 1)), Food((0, 0))],
        )

        self.assertEqual(select_food_path(state), [(0, 1), (0, 0)])

    def test_empty_food_list_returns_none(self) -> None:
        """Return None when there is no food to target."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(0, 0)], Direction.RIGHT),
            AI=Snake([(1, 1)], Direction.UP),
            foods=[],
        )

        self.assertIsNone(select_food_path(state))

    def test_no_reachable_food_returns_none(self) -> None:
        """Return None when every food item is behind a blocked column."""
        state = GameState(
            board=Board(3, 3),
            player=Snake([(1, 0), (1, 1), (1, 2)], Direction.UP),
            AI=Snake([(0, 1)], Direction.UP),
            foods=[Food((2, 0)), Food((2, 2))],
        )

        self.assertIsNone(select_food_path(state))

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
