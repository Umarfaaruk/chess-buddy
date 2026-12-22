import chess
import pytest

from chess_buddy import game


@pytest.mark.parametrize("text", ["e2e4", "E2E4", " e2-e4 ", "e2 e4", "e4"])
def test_accepts_common_ways_to_type_a_move(text):
    assert game.parse_move(chess.Board(), text) == chess.Move.from_uci("e2e4")


def test_accepts_standard_notation():
    assert game.parse_move(chess.Board(), "Nf3") == chess.Move.from_uci("g1f3")


@pytest.mark.parametrize("text", ["", "e2e5", "hello", "0000", "--", "Qh5", "<b>x</b>"])
def test_rejects_bad_input(text):
    with pytest.raises(ValueError):
        game.parse_move(chess.Board(), text)


@pytest.mark.parametrize(("text", "piece"), [("e7e8", chess.QUEEN), ("e7e8n", chess.KNIGHT)])
def test_promotion(text, piece):
    board = chess.Board("8/4P1k1/8/8/8/8/8/4K3 w - - 0 1")
    assert game.parse_move(board, text).promotion == piece


def test_castling():
    board = chess.Board("4k3/8/8/8/8/8/8/4K2R w K - 0 1")
    assert game.parse_move(board, "O-O") == game.parse_move(board, "e1g1")


@pytest.mark.parametrize(
    ("fen", "expected"),
    [
        (chess.STARTING_FEN, None),
        ("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1", "stalemate"),
        ("7k/8/6K1/8/8/8/8/8 w - - 0 1", "enough pieces"),
        ("7k/8/6K1/8/8/8/8/R7 w - - 100 90", "Fifty"),
        ("7k/6Q1/6K1/8/8/8/8/8 b - - 0 1", "You won"),
        ("8/8/8/8/8/6k1/6q1/7K w - - 0 1", "Chess Buddy won"),
    ],
)
def test_result(fen, expected):
    result = game.result_text(chess.Board(fen), chess.WHITE)
    assert result is None if expected is None else expected in result


def test_threefold_repetition_is_a_draw():
    board = chess.Board()
    for san in ["Nf3", "Nf6", "Ng1", "Ng8"] * 2:
        assert game.result_text(board, chess.WHITE) is None
        board.push_san(san)
    assert "three times" in game.result_text(board, chess.WHITE)
    assert '[Result "1/2-1/2"]' in game.to_pgn(board, chess.WHITE)


def test_undo_removes_the_player_move_and_the_reply():
    board = chess.Board()
    for san in ["e4", "e5", "Nf3", "Nc6"]:
        board.push_san(san)
    game.undo(board, chess.WHITE)
    assert [move.uci() for move in board.move_stack] == ["e2e4", "e7e5"]


def test_undo_keeps_the_engine_opening_move_when_playing_black():
    board = chess.Board()
    board.push_san("e4")
    assert not game.can_undo(board, chess.BLACK)
    board.push_san("e5")
    game.undo(board, chess.BLACK)
    assert [move.uci() for move in board.move_stack] == ["e2e4"]


def test_move_rows():
    board = chess.Board()
    for san in ["e4", "e5", "Nf3"]:
        board.push_san(san)
    assert game.move_rows(board) == [
        {"#": 1, "White": "e4", "Black": "e5"},
        {"#": 2, "White": "Nf3", "Black": ""},
    ]
