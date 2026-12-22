"""Runs the real page against the real Stockfish engine."""

from pathlib import Path

import chess
import pytest
from streamlit.testing.v1 import AppTest

from chess_buddy import engine

APP = str(Path(__file__).parent.parent / "streamlit_app.py")

needs_stockfish = pytest.mark.skipif(engine.find_stockfish() is None, reason="Stockfish is not installed")


def start():
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert not app.exception
    return app


def button(app, label):
    return next(item for item in app.button if item.label == label)


def play(app, text):
    app.text_input(key="move_text").set_value(text)
    button(app, "Play move").click().run()
    assert not app.exception
    return app


@needs_stockfish
def test_engine_replies_and_undo_restores_the_start():
    app = play(start(), "e2e4")
    assert len(app.session_state.board.move_stack) == 2
    assert "Chess Buddy played" in app.info[0].value
    button(app, "Undo").click().run()
    assert app.session_state.board.fen() == chess.STARTING_FEN


@needs_stockfish
def test_playing_black_lets_the_engine_open():
    app = start()
    app.radio(key="side").set_value("Black").run()
    button(app, "New game").click().run()
    assert len(app.session_state.board.move_stack) == 1
    assert app.session_state.board.turn == chess.BLACK
    assert "You are playing Black" in app.info[0].value


def test_illegal_move_is_explained_and_changes_nothing():
    app = play(start(), "e2e5")
    assert "not a legal move" in app.warning[0].value
    assert app.session_state.board.fen() == chess.STARTING_FEN


def test_checkmate_ends_the_game():
    app = start()
    app.session_state.board = chess.Board("7k/5Q2/6K1/8/8/8/8/8 w - - 0 1")
    app.run()
    play(app, "f7g7")
    assert "You won" in app.success[0].value
    assert app.text_input(key="move_text").disabled


def test_missing_engine_can_be_retried(monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(engine, "find_stockfish", lambda: None)
        app = play(start(), "e2e4")
        assert "not installed" in app.error[0].value
        assert app.text_input(key="move_text").disabled
    monkeypatch.setattr("chess_buddy.engine.choose_move", lambda board, elo: chess.Move.from_uci("e7e5"))
    button(app, "Try again").click().run()
    assert not app.error
    assert app.session_state.board.peek() == chess.Move.from_uci("e7e5")


@needs_stockfish
@pytest.mark.parametrize("elo", [1, *engine.LEVELS.values(), 9999])
def test_every_level_returns_a_legal_move(elo):
    board = chess.Board()
    assert engine.choose_move(board, elo) in board.legal_moves
