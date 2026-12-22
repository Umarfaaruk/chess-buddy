"""Chess Buddy: play chess against Stockfish in the browser."""

import base64

import chess
import chess.svg
import streamlit as st

from chess_buddy import game
from chess_buddy.engine import LEVELS, EngineError, choose_move

BOARD_COLORS = {
    "square light": "#f0d9b5",
    "square dark": "#b58863",
    "square light lastmove": "#e6cf6d",
    "square dark lastmove": "#c9a53f",
}
SIDES = {"White": chess.WHITE, "Black": chess.BLACK}


def new_game() -> None:
    st.session_state.board = chess.Board()
    st.session_state.player = SIDES[st.session_state.get("side", "White")]
    st.session_state.move_error = None
    st.session_state.engine_error = None


def play_move() -> None:
    board = st.session_state.board
    try:
        board.push(game.parse_move(board, st.session_state.move_text))
        st.session_state.move_error = None
    except ValueError as error:
        st.session_state.move_error = str(error)


def undo_move() -> None:
    game.undo(st.session_state.board, st.session_state.player)
    st.session_state.move_error = None
    st.session_state.engine_error = None


def retry_engine() -> None:
    st.session_state.engine_error = None


def render_board(board: chess.Board, player: chess.Color) -> None:
    svg = chess.svg.board(
        board,
        orientation=player,
        lastmove=board.peek() if board.move_stack else None,
        check=board.king(board.turn) if board.is_check() else None,
        colors=BOARD_COLORS,
        size=480,
    )
    encoded = base64.b64encode(svg.encode()).decode()
    st.markdown(
        f'<img src="data:image/svg+xml;base64,{encoded}" alt="Chess board. Position: {board.fen()}" '
        'style="display:block; width:100%; max-width:480px; margin:0 auto 1rem; border-radius:8px;">',
        unsafe_allow_html=True,
    )


def status_text(board: chess.Board, player: chess.Color) -> str:
    if board.turn != player:
        return "Chess Buddy is thinking..."
    if not game.can_undo(board, player):
        color = "White" if player == chess.WHITE else "Black"
        text = f"You are playing {color}. Your move."
    else:
        text = "Your move."
    if board.move_stack:
        previous = board.copy()
        last_move = previous.pop()
        text = f"Chess Buddy played {previous.san(last_move)}. {text}"
    return f"Check! {text}" if board.is_check() else text


st.set_page_config(page_title="Chess Buddy", page_icon="♞", layout="centered")

if "board" not in st.session_state:
    new_game()

board: chess.Board = st.session_state.board
player: chess.Color = st.session_state.player
result = game.result_text(board, player)
engine_to_move = result is None and board.turn != player

with st.sidebar:
    st.header("Settings")
    level = st.selectbox("Difficulty", list(LEVELS), index=1, help="Applies from the next move.")
    st.radio("Play as", list(SIDES), key="side", horizontal=True, help="Applies to the next new game.")
    st.header("Moves")
    if board.move_stack:
        st.dataframe(game.move_rows(board), hide_index=True)
        st.download_button(
            "Download game (PGN)",
            game.to_pgn(board, player),
            file_name="chess-buddy.pgn",
            mime="application/x-chess-pgn",
        )
    else:
        st.caption("Moves will be listed here.")

st.title("Chess Buddy", text_alignment="center")
render_board(board, player)

if result:
    st.success(result)
elif st.session_state.engine_error:
    st.error(st.session_state.engine_error)
    st.button("Try again", on_click=retry_engine)
else:
    st.info(status_text(board, player))

if st.session_state.move_error:
    st.warning(st.session_state.move_error)

with st.form("move_form", clear_on_submit=True, border=False):
    st.text_input(
        "Your move",
        key="move_text",
        placeholder="e2e4 or Nf3",
        disabled=result is not None or engine_to_move,
    )
    st.form_submit_button(
        "Play move",
        type="primary",
        on_click=play_move,
        disabled=result is not None or engine_to_move,
        width="stretch",
    )

undo_column, new_game_column = st.columns(2)
undo_column.button("Undo", on_click=undo_move, disabled=not game.can_undo(board, player), width="stretch")
new_game_column.button("New game", on_click=new_game, width="stretch")

if engine_to_move and not st.session_state.engine_error:
    try:
        board.push(choose_move(board, LEVELS[level]))
    except EngineError as error:
        st.session_state.engine_error = str(error)
    st.rerun()
