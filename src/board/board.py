from src.pieces.piece import Piece
from src.pieces.king import King
from src.pieces.queen import Queen
from src.pieces.rook import Rook
from src.pieces.bishop import Bishop
from src.pieces.knight import Knight
from src.pieces.pawn import Pawn

PROMOTION_PIECES = ("queen", "rook", "bishop", "knight")
PIECE_BY_NAME = {
    "king": King,
    "queen": Queen,
    "rook": Rook,
    "bishop": Bishop,
    "knight": Knight,
    "pawn": Pawn,
}


def make_piece(name: str, position, color: str) -> Piece:
    cls = PIECE_BY_NAME[name]
    return cls(position, color)


class Board:
    def __init__(self):
        self.grid = [[None] * 8 for _ in range(8)]
        self.setup_start_position()

    def setup_start_position(self):
        self.grid[0] = [
            Rook((0, 0), "black"), Knight((0, 1), "black"), Bishop((0, 2), "black"),
            Queen((0, 3), "black"), King((0, 4), "black"), Bishop((0, 5), "black"),
            Knight((0, 6), "black"), Rook((0, 7), "black"),
        ]
        self.grid[1] = [Pawn((1, c), "black") for c in range(8)]
        for r in range(2, 6):
            self.grid[r] = [None] * 8
        self.grid[6] = [Pawn((6, c), "white") for c in range(8)]
        self.grid[7] = [
            Rook((7, 0), "white"), Knight((7, 1), "white"), Bishop((7, 2), "white"),
            Queen((7, 3), "white"), King((7, 4), "white"), Bishop((7, 5), "white"),
            Knight((7, 6), "white"), Rook((7, 7), "white"),
        ]

    def get_piece(self, pos):
        r, c = pos
        return self.grid[r][c]

    def copy(self):
        duplicate = Board.__new__(Board)
        duplicate.grid = [[None] * 8 for _ in range(8)]
        for r in range(8):
            for c in range(8):
                piece = self.grid[r][c]
                if piece:
                    duplicate.grid[r][c] = piece.clone_at((r, c))
        return duplicate

    def move_piece(self, from_pos, to_pos):
        fr, fc = from_pos
        tr, tc = to_pos
        piece = self.grid[fr][fc]
        captured = self.grid[tr][tc]
        self.grid[tr][tc] = piece
        self.grid[fr][fc] = None
        if piece:
            piece.position = (tr, tc)
            piece.has_moved = True
        return captured

    @staticmethod
    def is_promotion_square(pos, color: str) -> bool:
        r, _ = pos
        return (color == "white" and r == 0) or (color == "black" and r == 7)

    def pawn_needs_promotion(self, pos) -> bool:
        piece = self.get_piece(pos)
        return bool(piece and piece.name == "pawn" and self.is_promotion_square(pos, piece.color))

    def promote_pawn_at(self, pos, piece_name: str = "queen"):
        r, c = pos
        piece = self.grid[r][c]
        if not piece or piece.name != "pawn":
            return
        if piece_name not in PROMOTION_PIECES:
            piece_name = "queen"
        if self.is_promotion_square(pos, piece.color):
            self.grid[r][c] = make_piece(piece_name, pos, piece.color)

    def in_bounds(self, pos):
        r, c = pos
        return 0 <= r < 8 and 0 <= c < 8
