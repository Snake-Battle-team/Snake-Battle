"""
Team 6 - Snake Battle
Computer Sciences I

Miguel Angel Quintero Puentes
Brayan Esteban Bonilla Piñeros
Luis Felipe Zubieta Rincón
Suhayl Mariana Barrantes Alvarado
"""

import pygame

from game.contracts import Direction, GameStatus
from game.game import Game
from opponent.ai import decide_move
from ui.ui import FPS, UI, UIAction

BOARD_WIDTH = 20
BOARD_HEIGHT = 20

def main() -> None:


    game = Game(BOARD_WIDTH, BOARD_HEIGHT)
    ui = UI(BOARD_WIDTH, BOARD_HEIGHT)
    player_direction = game.state.player.direction
    running = True

    try:
        while running:
            player_input = ui.read_input()

            if player_input.quit:
                running = False
                continue

            if player_input.direction is not None:
                player_direction = Direction(player_input.direction)

            action = player_input.action

            if player_input.toggle_pause or action == UIAction.PAUSE:
                if game.state.status == GameStatus.RUNNING:
                    game.pause()
                elif game.state.status == GameStatus.PAUSE:
                    game.resume()
            elif action == UIAction.START:
                game.start()
                player_direction = game.state.player.direction
            elif action == UIAction.RESUME:
                game.resume()
            elif action == UIAction.RESTART:
                game.restart()
                player_direction = game.state.player.direction

            if game.state.status == GameStatus.RUNNING and ui.step_due():
                ai_direction = decide_move(game.state)

                if ai_direction is None:
                    ai_direction = game.state.AI.direction

                game.step(player_direction, ai_direction)

            ui.draw(game.state)
            ui.clock.tick(FPS)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()