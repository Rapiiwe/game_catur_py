from .piece import Piece

class Pawn(Piece):
    def __init__(self, position, color):
        super().__init__(position, color, "pawn")

    def legal_moves(self, board):
        moves = []
        r,c = self.position
        direction = -1 if self.color=="white" else 1
        # one forward
        one = (r+direction, c)
        if board.in_bounds(one) and board.get_piece(one) is None:
            moves.append(one)
            # two forward from start
            start_row = 6 if self.color=="white" else 1
            two = (r+2*direction, c)
            if r==start_row and board.get_piece(two) is None:
                moves.append(two)
        # captures
        for dc in (-1,1):
            cap = (r+direction, c+dc)
            if board.in_bounds(cap):
                p = board.get_piece(cap)
                if p and p.color != self.color:
                    moves.append(cap)
        # en passant and promotion handled in rules.py
        return moves
