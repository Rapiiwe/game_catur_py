import random
from src.board.board import Board
from src.game.rules import (
    PIECE_VALUE,
    all_legal_moves,
    apply_move,
    evaluate_board,
    is_checkmate,
    is_in_check,
    opponent,
)


def choose_ai_move(board: Board, ai_color: str, difficulty: str):
    moves = all_legal_moves(board, ai_color)
    if not moves:
        return None

    if difficulty == "easy":
        return _choose_easy(moves)
    if difficulty == "medium":
        return _choose_medium(board, ai_color, moves)
    return _choose_hard(board, ai_color, moves)


def _choose_easy(moves):
    return random.choice(moves)


def _choose_medium(board: Board, ai_color: str, moves):
    opp = opponent(ai_color)
    scored = []
    for from_pos, to_pos in moves:
        score = 0
        target = board.get_piece(to_pos)
        if target:
            score += PIECE_VALUE[target.name] + 20

        trial = board.copy()
        apply_move(trial, from_pos, to_pos)
        if is_checkmate(trial, opp):
            score += 5000
        elif is_in_check(trial, opp):
            score += 80

        mover = board.get_piece(from_pos)
        if mover:
            trial2 = board.copy()
            apply_move(trial2, from_pos, to_pos)
            if is_in_check(trial2, ai_color):
                score -= 200

        score += random.randint(0, 15)
        scored.append((score, from_pos, to_pos))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_n = max(1, min(3, len(scored)))
    pick = random.choice(scored[:top_n])
    return pick[1], pick[2]


def _choose_hard(board: Board, ai_color: str, moves):
    depth = 3
    best_score = float("-inf")
    best_moves = []
    for from_pos, to_pos in moves:
        trial = board.copy()
        apply_move(trial, from_pos, to_pos)
        score = _minimax(trial, depth - 1, False, ai_color, float("-inf"), float("inf"))
        if score > best_score:
            best_score = score
            best_moves = [(from_pos, to_pos)]
        elif score == best_score:
            best_moves.append((from_pos, to_pos))
    return random.choice(best_moves) if best_moves else random.choice(moves)


def _minimax(board: Board, depth: int, maximizing: bool, ai_color: str, alpha: float, beta: float) -> int:
    if depth == 0:
        return evaluate_board(board, ai_color)

    current = ai_color if maximizing else opponent(ai_color)
    moves = all_legal_moves(board, current)

    if not moves:
        if is_in_check(board, current):
            return 99999 if not maximizing else -99999
        return 0

    if maximizing:
        value = float("-inf")
        for from_pos, to_pos in moves:
            trial = board.copy()
            apply_move(trial, from_pos, to_pos)
            value = max(value, _minimax(trial, depth - 1, False, ai_color, alpha, beta))
            alpha = max(alpha, value)
            if beta <= alpha:
                break
        return int(value)

    value = float("inf")
    for from_pos, to_pos in moves:
        trial = board.copy()
        apply_move(trial, from_pos, to_pos)
        value = min(value, _minimax(trial, depth - 1, True, ai_color, alpha, beta))
        beta = min(beta, value)
        if beta <= alpha:
            break
    return int(value)
