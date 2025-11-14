# Minesweeper (pygame)

A lightweight remake of the classic Minesweeper game written with Python 3. The game window is powered by `pygame` and supports the usual interactions (left click to reveal, right click to flag, press **R** to restart the board). The first click is always safe.

## Prerequisites

- Python 3.10+ (tested with 3.11)
- `pygame` (install via `pip install -r requirements.txt`)

## Running the game

```bash
pip install -r requirements.txt
python minesweeper.py
```

## Controls

- **Left Click**: Reveal a tile.
- **Right Click**: Flag or unflag a suspected mine.
- **R**: Reset the board at any time.
- **Close Window**: Exit the game gracefully.

Feel free to tune `rows`, `cols`, or `mines` when instantiating `MinesweeperGame` in `minesweeper.py` to create different boards.
