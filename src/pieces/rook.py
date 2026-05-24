from .piece import Piece

class Rook(Piece):
    def __init__(self, position, color):
        super().__init__(position, color, "rook")

    def legal_moves(self, board):
        moves = []
        r,c = self.position
        directions = [(1,0),(-1,0),(0,1),(0,-1)]
        for dr,dc in directions:
            nr, nc = r+dr, c+dc
            while board.in_bounds((nr,nc)):
                p = board.get_piece((nr,nc))
                if p is None:
                    moves.append((nr,nc))
                else:
                    if p.color != self.color:
                        moves.append((nr,nc))
                    break
                nr += dr; nc += dc
        return moves
