from .piece import Piece

class King(Piece):
    def __init__(self, position, color):
        super().__init__(position, color, "king")

    def legal_moves(self, board):
        moves = []
        r,c = self.position
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                if dr==0 and dc==0: continue
                to = (r+dr, c+dc)
                if board.in_bounds(to):
                    p = board.get_piece(to)
                    if p is None or p.color != self.color:
                        moves.append(to)
        # castling NOT implemented here (see rules.py)
        return moves
