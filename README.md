# Chess Buddy

Play chess against the Stockfish engine in your browser. Built with Python and Streamlit.

**Play it here:** https://chess-buddy.streamlit.app/

![A game in progress, with the board, move input and move list](docs/screenshot.png)

## Features

- Four difficulty levels, from Beginner (about 1350 Elo) to Grandmaster (about 2800)
- Play as White or Black
- Undo, a move list, and highlighting for the last move and checks
- Detects checkmate, stalemate, insufficient material, threefold repetition and the fifty-move rule
- Download a game as PGN to open it in other chess apps

## Entering moves

Type a move and press Enter. Both common formats work:

| Move | Coordinates | Standard notation |
| --- | --- | --- |
| Pawn from e2 to e4 | `e2e4` | `e4` |
| Knight from g1 to f3 | `g1f3` | `Nf3` |
| Castle kingside as White | `e1g1` | `O-O` |
| Promote to a knight | `e7e8n` | `e8=N` |

With coordinates, a pawn that reaches the last rank becomes a queen unless you name another piece.

## Run it locally

You need Python 3.11 or newer and Stockfish.

1. Install Stockfish:
   - **Debian or Ubuntu:** `sudo apt install stockfish`
   - **macOS:** `brew install stockfish`
   - **Windows:** download it from [stockfishchess.org](https://stockfishchess.org/download/) and put the
     `.exe` in a folder named `stockfish` inside this project.

   If it is installed somewhere else, set the `STOCKFISH_PATH` environment variable to the executable.

2. Get the code and start the app:

   ```bash
   git clone https://github.com/Umarfaaruk/chess-buddy.git
   cd chess-buddy
   pip install -r requirements.txt
   streamlit run streamlit_app.py
   ```

The app opens at http://localhost:8501.

## Project layout

| Path | Purpose |
| --- | --- |
| `streamlit_app.py` | The page: board, controls and turn order |
| `chess_buddy/game.py` | Reading moves, game results, undo and PGN export |
| `chess_buddy/engine.py` | Finding and running Stockfish |
| `tests/` | Tests for the rules, the engine and the page |
| `packages.txt` | System packages that Streamlit Community Cloud installs |

## Development

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```

Tests that need Stockfish are skipped when it is not installed.

## Author

Mahmmed Umar Faaruk

## License

[Apache License 2.0](LICENSE)
