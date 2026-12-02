# Snake Battle

## Team
- Miguel Angel Quintero Puentes
- Brayan Esteban Bonilla Piñeros
- Luis Felipe Zubieta Rincón
- Suhayl Mariana Barrantes Alvarado

## Overview

Snake Battle is a grid-based game built with Python and Pygame. The player controls one snake while an AI opponent controls another. Both snakes move on the same board, compete for food, and try to avoid collisions.

## Features

- A player-controlled snake and an AI-controlled snake that move simultaneously.
- Three food items on the board at all times, with random spawning.
- Snake growth and scoring.
- Collision detection against walls, the snake's own body and the other snake.
- An AI opponent that uses a FIFO queue, BFS, a Greedy food choice and a fallback move.

## Requirements

- Python 3.9 or later.
- Pygame. No other external libraries are used.

## Installation

Create and activate a virtual environment, then install Pygame:

__Windows (PowerShell):__
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pygame
```
__macOS and Linux:__
```powershell
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pygame
```

## Run the Game

From the project root:
```powershell
python main.py
```

The board is 20 x 20 cells by default. It can be changed with `BOARD_WIDTH` and `BOARD_HEIGHT` in `main.py`.

## Controls

- __Arrow keys or WASD:__ move the player's snake
- __P__: Pause or resume the match
- __Esc or window close button:__ Exit
- Use the __on-screen buttons__ to start o restar the match

## Game Rules
- Each snake moves one cell per turn, and both snakes move at the same time.
- A snake cannot turn straight back into its own neck.
- Eating food makes the snake grow by one segment and adds one point to its score. A new food item appears so the board keeps three.
- A snake is eliminated if its head hits a wall, its own body or the other snake.
- If both heads reach the same cell, or both snakes are eliminated in the same turn, the match ends in a draw.
- If only one snake is eliminated, the other one wins.

A match goes through these states: `READY`, `RUNNING`, `PAUSE`, `PLAYER_WIN`, `AI_WIN` and `DRAW`.

## How the Oponnent Works

The opponent decides its direction on every turn from the current game state, never from what is drawn on the screen.

1. __Queue:__ A FIFO queue implemented with linked nodes stores the cells that BFS still has to visit.
2. __BFS (breadth-first search):__ It finds the shortest path from the AI's head to a food item, avoiding the board limits and both snakes. Every move has the same cost, so BFS returns the path with the fewest moves. If the food cannot be reached, it reports that there is no path.
3. __Greedy selection:__ BFS runs once per food item, and the opponent picks the food with the shortest path. If two paths have the same length, it keeps the first food in the list.
Fallback move. If no food can be reached, the opponent checks up, down, left and right, in that order, and takes the first cell that is inside the board and free. It never chooses the opposite of its current direction.
4. __Decision:__ decide_move takes the first step of the chosen path. If there is no path and no safe move, it returns None, and the game loop then keeps the AI's current direction and lets the game resolve the turn.

The AI only reads the game state. It does not depend on Pygame, so it can be tested without opening a window.

## Project Structure

```powershell
Snake-Battle/
├── main.py
├── game.py
├── opponent.py
├── ui.py
├── test.py
├── docs/
│   └── Final Report Snake Battle.pdf
│   └── FinalDeliverySlides Snake Battle.pdf
│   └── Paper Snake Battle.pdf
│   └── Poster Snake Battle.pdf
│   └── checkpoint-week-8.pdf
├── README.md
├── LICENSE
└── .gitignore
```

- `main.py` starts the game and connect its components.
- `game.py` contains the board, snakes, food, game state, collisiones, and rules.
- `opponent.py` contains the queue, BFS, Greedy selection, fallback, and AI decision.
- `ui.py` draws the game and reads player input.
- `test.py` contains the automated tests.
- `docs/` contains the important documents of the project. 

## Run the test

```powershell
python test.py -v
```

The tests use only the Python standard library. They cover snake movement, the game state and lifecycle, collisions, food spawning, the queue, BFS, Greedy selection, the fallback move and the AI decision together with the game step.

## License
See the LICENSE file.