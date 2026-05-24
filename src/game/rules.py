from src.board.board import Board

PIECE_VALUE = {
    "pawn": 100, "knight": 320, "bishop": 330,
    "rook": 500, "queen": 900, "king": 20000,
}


def legal_moves_for(board: Board, piece, from_pos):
    legal = []
    for mv in piece.legal_moves(board):
        b2 = board.copy()
        b2.move_piece(from_pos, mv)
        if not is_in_check(b2, piece.color):
            legal.append(mv)
    return legal


def all_legal_moves(board: Board, color: str) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    moves = []
    for r in range(8):
        for c in range(8):
            piece = board.get_piece((r, c))
            if piece and piece.color == color:
                from_pos = (r, c)
                for to_pos in legal_moves_for(board, piece, from_pos):
                    moves.append((from_pos, to_pos))
    return moves


def apply_move(board: Board, from_pos, to_pos, promotion: str = "queen"):
    captured = board.move_piece(from_pos, to_pos)
    if board.pawn_needs_promotion(to_pos):
        board.promote_pawn_at(to_pos, promotion)
    return captured


def opponent(color: str) -> str:
    return "black" if color == "white" else "white"


def is_in_check(board: Board, color: str):
    king_pos = None
    for r in range(8):
        for c in range(8):
            p = board.get_piece((r, c))
            if p and p.color == color and p.name == "king":
                king_pos = (r, c)
                break
        if king_pos:
            break
    if not king_pos:
        return True
    opp = opponent(color)
    for r in range(8):
        for c in range(8):
            p = board.get_piece((r, c))
            if p and p.color == opp:
                if king_pos in p.legal_moves(board):
                    return True
    return False


def is_checkmate(board: Board, color: str):
    if not is_in_check(board, color):
        return False
    for r in range(8):
        for c in range(8):
            p = board.get_piece((r, c))
            if p and p.color == color and legal_moves_for(board, p, (r, c)):
                return False
    return True


def is_stalemate(board: Board, color: str):
    if is_in_check(board, color):
        return False
    return not all_legal_moves(board, color)


def evaluate_board(board: Board, for_color: str) -> int:
    score = 0
    for r in range(8):
        for c in range(8):
            p = board.get_piece((r, c))
            if not p:
                continue
            val = PIECE_VALUE[p.name]
            if p.color == for_color:
                score += val
            else:
                score -= val
    return score
