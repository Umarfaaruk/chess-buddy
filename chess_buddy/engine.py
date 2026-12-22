"""Finds and talks to the Stockfish chess engine."""

import os
import shutil
from pathlib import Path

import chess
import chess.engine

PROJECT_ROOT = Path(__file__).resolve().parent.parent
THINKING_SECONDS = 0.5

# Approximate Elo rating for each difficulty level.
LEVELS = {
    "Beginner": 1350,
    "Intermediate": 1700,
    "Advanced": 2200,
    "Grandmaster": 2800,
}


class EngineError(RuntimeError):
    """Stockfish is missing or did not return a move."""


def find_stockfish() -> str | None:
    """Look in STOCKFISH_PATH, the system PATH, Debian's games folder, then ./stockfish."""
    candidates = [
        os.environ.get("STOCKFISH_PATH"),
        shutil.which("stockfish"),
        "/usr/games/stockfish",
        *sorted((PROJECT_ROOT / "stockfish").glob("stockfish*.exe")),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(candidate)
    return None


def choose_move(board: chess.Board, elo: int) -> chess.Move:
    """Ask Stockfish for a move at roughly the given strength.

    The engine is started for each move and closed again, so sessions that are
    abandoned in the browser do not leave processes running on the server.
    """
    path = find_stockfish()
    if path is None:
        raise EngineError("Stockfish is not installed. See the README for setup steps.")
    try:
        with chess.engine.SimpleEngine.popen_uci(path) as engine:
            limits = engine.options.get("UCI_Elo")
            if limits is not None:
                # The supported range differs between Stockfish versions.
                rating = max(limits.min, min(limits.max, elo))
                engine.configure({"UCI_LimitStrength": True, "UCI_Elo": rating})
            move = engine.play(board, chess.engine.Limit(time=THINKING_SECONDS)).move
    except (OSError, TimeoutError, chess.engine.EngineError) as error:
        raise EngineError("Stockfish stopped unexpectedly.") from error
    if move is None:
        raise EngineError("Stockfish did not return a move.")
    return move
