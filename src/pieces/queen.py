from .rook import Rook
from .bishop import Bishop
from .piece import Piece

class Queen(Piece):
    def __init__(self, position, color):
        super().__init__(position, color, "queen")

    def legal_moves(self, board):
        # combine rook and bishop moves
        moves = []
        moves.extend(Rook(self.position, self.color).legal_moves(board))
        moves.extend(Bishop(self.position, self.color).legal_moves(board))
        return moves
