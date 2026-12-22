"""Chess helpers that know nothing about Streamlit."""

import chess
import chess.pgn


def parse_move(board: chess.Board, text: str) -> chess.Move:
    """Turn typed input into a legal move, or raise ValueError with a readable reason.

    Accepts coordinates ("e2e4", "E2-E4", "e7e8n") and standard notation ("Nf3", "O-O").
    A pawn reaching the last rank becomes a queen unless another piece is named.
    """
    text = text.strip()
    if not text:
        raise ValueError("Type a move first, for example e2e4.")

    coordinates = text.lower().replace("-", "").replace(" ", "")
    try:
        move = chess.Move.from_uci(coordinates)
    except ValueError:
        return _parse_standard_notation(board, text)

    if move in board.legal_moves:
        return move
    if move and move.promotion is None:
        promotion = chess.Move(move.from_square, move.to_square, chess.QUEEN)
        if promotion in board.legal_moves:
            return promotion
    raise ValueError(f"{text} is not a legal move here. Try another one.")


def _parse_standard_notation(board: chess.Board, text: str) -> chess.Move:
    try:
        move = board.parse_san(text)
    except (chess.IllegalMoveError, chess.AmbiguousMoveError) as error:
        raise ValueError(f"{text} is not a legal move here, or fits more than one piece.") from error
    except ValueError as error:
        raise ValueError(f"Could not read '{text}'. Use a format like e2e4 or Nf3.") from error
    if not move:  # python-chess reads "--" as a null move
        raise ValueError(f"Could not read '{text}'. Use a format like e2e4 or Nf3.")
    return move


def result_text(board: chess.Board, player: chess.Color) -> str | None:
    """Describe how the game ended, or return None while it is still going."""
    if board.is_checkmate():
        return "Checkmate! Chess Buddy won." if board.turn == player else "Checkmate! You won."
    if board.is_stalemate():
        return "Draw by stalemate."
    if board.is_insufficient_material():
        return "Draw. Neither side has enough pieces to win."
    if board.is_repetition(3):
        return "Draw. The same position came up three times."
    if board.is_fifty_moves():
        return "Draw. Fifty moves passed without a capture or pawn move."
    return None


def can_undo(board: chess.Board, player: chess.Color) -> bool:
    """True once the player has made at least one move."""
    return len(board.move_stack) > (0 if player == chess.WHITE else 1)


def undo(board: chess.Board, player: chess.Color) -> None:
    """Take back the player's last move, along with any reply to it."""
    if not can_undo(board, player):
        return
    board.pop()
    while board.turn != player:
        board.pop()


def move_rows(board: chess.Board) -> list[dict[str, str | int]]:
    """List the game as numbered White and Black moves."""
    replay = board.root()
    rows: list[dict[str, str | int]] = []
    for move in board.move_stack:
        san = replay.san_and_push(move)
        if replay.turn == chess.BLACK:
            rows.append({"#": len(rows) + 1, "White": san, "Black": ""})
        else:
            rows[-1]["Black"] = san
    return rows


def to_pgn(board: chess.Board, player: chess.Color) -> str:
    """Export the game in PGN, the format other chess apps can open."""
    game = chess.pgn.Game.from_board(board)
    game.headers["Event"] = "Chess Buddy game"
    game.headers["White"] = "You" if player == chess.WHITE else "Chess Buddy"
    game.headers["Black"] = "Chess Buddy" if player == chess.WHITE else "You"
    if game.headers["Result"] == "*" and result_text(board, player):
        game.headers["Result"] = "1/2-1/2"
    return str(game)
