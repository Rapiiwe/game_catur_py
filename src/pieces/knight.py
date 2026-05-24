from .piece import Piece

class Knight(Piece):
    def __init__(self, position, color):
        super().__init__(position, color, "knight")

    def legal_moves(self, board):
        moves = []
        r,c = self.position
        deltas = [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]
        for dr,dc in deltas:
            to = (r+dr, c+dc)
            if board.in_bounds(to):
                p = board.get_piece(to)
                if p is None or p.color != self.color:
                    moves.append(to)
        return moves
