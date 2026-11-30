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

            ui.draw(game.state)
            ui.clock.tick(FPS)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()