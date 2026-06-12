"""
Chess Engine - Core Logic
Handles board state, legal move generation, and game rules.
"""

# Piece values for evaluation
PIECE_VALUES = {
    'P': 100, 'N': 320, 'B': 330, 'R': 500, 'Q': 900, 'K': 20000,
    'p': -100, 'n': -320, 'b': -330, 'r': -500, 'q': -900, 'k': -20000
}

# Piece-square tables (positional bonuses, white's perspective)
PAWN_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
   50, 50, 50, 50, 50, 50, 50, 50,
   10, 10, 20, 30, 30, 20, 10, 10,
    5,  5, 10, 25, 25, 10,  5,  5,
    0,  0,  0, 20, 20,  0,  0,  0,
    5, -5,-10,  0,  0,-10, -5,  5,
    5, 10, 10,-20,-20, 10, 10,  5,
    0,  0,  0,  0,  0,  0,  0,  0
]
KNIGHT_TABLE = [
   -50,-40,-30,-30,-30,-30,-40,-50,
   -40,-20,  0,  0,  0,  0,-20,-40,
   -30,  0, 10, 15, 15, 10,  0,-30,
   -30,  5, 15, 20, 20, 15,  5,-30,
   -30,  0, 15, 20, 20, 15,  0,-30,
   -30,  5, 10, 15, 15, 10,  5,-30,
   -40,-20,  0,  5,  5,  0,-20,-40,
   -50,-40,-30,-30,-30,-30,-40,-50
]
BISHOP_TABLE = [
   -20,-10,-10,-10,-10,-10,-10,-20,
   -10,  0,  0,  0,  0,  0,  0,-10,
   -10,  0,  5, 10, 10,  5,  0,-10,
   -10,  5,  5, 10, 10,  5,  5,-10,
   -10,  0, 10, 10, 10, 10,  0,-10,
   -10, 10, 10, 10, 10, 10, 10,-10,
   -10,  5,  0,  0,  0,  0,  5,-10,
   -20,-10,-10,-10,-10,-10,-10,-20
]
ROOK_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
    5, 10, 10, 10, 10, 10, 10,  5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
    0,  0,  0,  5,  5,  0,  0,  0
]
QUEEN_TABLE = [
   -20,-10,-10, -5, -5,-10,-10,-20,
   -10,  0,  0,  0,  0,  0,  0,-10,
   -10,  0,  5,  5,  5,  5,  0,-10,
    -5,  0,  5,  5,  5,  5,  0, -5,
     0,  0,  5,  5,  5,  5,  0, -5,
   -10,  5,  5,  5,  5,  5,  0,-10,
   -10,  0,  5,  0,  0,  0,  0,-10,
   -20,-10,-10, -5, -5,-10,-10,-20
]
KING_TABLE = [
   -30,-40,-40,-50,-50,-40,-40,-30,
   -30,-40,-40,-50,-50,-40,-40,-30,
   -30,-40,-40,-50,-50,-40,-40,-30,
   -30,-40,-40,-50,-50,-40,-40,-30,
   -20,-30,-30,-40,-40,-30,-30,-20,
   -10,-20,-20,-20,-20,-20,-20,-10,
    20, 20,  0,  0,  0,  0, 20, 20,
    20, 30, 10,  0,  0, 10, 30, 20
]
PST = {'P': PAWN_TABLE, 'N': KNIGHT_TABLE, 'B': BISHOP_TABLE,
       'R': ROOK_TABLE, 'Q': QUEEN_TABLE, 'K': KING_TABLE}


class Move:
    """Represents a chess move with all relevant metadata."""
    def __init__(self, from_sq, to_sq, piece, captured=None,
                 promotion=None, is_castling=False, is_en_passant=False):
        self.from_sq = from_sq
        self.to_sq = to_sq
        self.piece = piece
        self.captured = captured
        self.promotion = promotion
        self.is_castling = is_castling
        self.is_en_passant = is_en_passant

    def __repr__(self):
        cols = 'abcdefgh'
        fr, fc = self.from_sq
        tr, tc = self.to_sq
        promo = f"={self.promotion}" if self.promotion else ""
        return f"{cols[fc]}{8-fr}{cols[tc]}{8-tr}{promo}"

    def __eq__(self, other):
        return (isinstance(other, Move) and
                self.from_sq == other.from_sq and
                self.to_sq == other.to_sq and
                self.promotion == other.promotion)


class GameState:
    """Full chess game state: board, turn, castling rights, en passant, history."""

    def __init__(self):
        self.board = [
            ['r','n','b','q','k','b','n','r'],
            ['p','p','p','p','p','p','p','p'],
            ['.','.','.','.','.','.','.','.'],
            ['.','.','.','.','.','.','.','.'],
            ['.','.','.','.','.','.','.','.'],
            ['.','.','.','.','.','.','.','.'],
            ['P','P','P','P','P','P','P','P'],
            ['R','N','B','Q','K','B','N','R'],
        ]
        self.white_to_move = True
        self.move_log = []
        self.castling_rights = [True, True, True, True]  # WK, WQ, BK, BQ
        self.castling_rights_log = [list(self.castling_rights)]
        self.en_passant_sq = None
        self.en_passant_log = [None]
        self.checkmate = False
        self.stalemate = False

    def make_move(self, move):
        r1, c1 = move.from_sq
        r2, c2 = move.to_sq
        self.board[r2][c2] = move.promotion if move.promotion else move.piece
        self.board[r1][c1] = '.'
        if move.is_en_passant:
            self.board[r1][c2] = '.'
        if move.is_castling:
            if c2 > c1:  # Kingside
                self.board[r1][c2-1] = self.board[r1][7]
                self.board[r1][7] = '.'
            else:         # Queenside
                self.board[r1][c2+1] = self.board[r1][0]
                self.board[r1][0] = '.'
        if move.piece.upper() == 'P' and abs(r2-r1) == 2:
            self.en_passant_sq = ((r1+r2)//2, c1)
        else:
            self.en_passant_sq = None
        self.en_passant_log.append(self.en_passant_sq)
        self._update_castling_rights(move)
        self.castling_rights_log.append(list(self.castling_rights))
        self.move_log.append(move)
        self.white_to_move = not self.white_to_move

    def undo_move(self):
        if not self.move_log:
            return
        move = self.move_log.pop()
        r1, c1 = move.from_sq
        r2, c2 = move.to_sq
        self.board[r1][c1] = move.piece
        self.board[r2][c2] = move.captured if move.captured else '.'
        if move.is_en_passant:
            self.board[r2][c2] = '.'
            self.board[r1][c2] = 'p' if self.white_to_move else 'P'
        if move.is_castling:
            if c2 > c1:
                self.board[r1][7] = self.board[r1][c2-1]
                self.board[r1][c2-1] = '.'
            else:
                self.board[r1][0] = self.board[r1][c2+1]
                self.board[r1][c2+1] = '.'
        self.en_passant_log.pop()
        self.en_passant_sq = self.en_passant_log[-1]
        self.castling_rights_log.pop()
        self.castling_rights = list(self.castling_rights_log[-1])
        self.white_to_move = not self.white_to_move
        self.checkmate = False
        self.stalemate = False

    def _update_castling_rights(self, move):
        r1, c1 = move.from_sq
        if move.piece == 'K':
            self.castling_rights[0] = self.castling_rights[1] = False
        elif move.piece == 'k':
            self.castling_rights[2] = self.castling_rights[3] = False
        elif move.piece == 'R':
            if r1 == 7 and c1 == 7: self.castling_rights[0] = False
            if r1 == 7 and c1 == 0: self.castling_rights[1] = False
        elif move.piece == 'r':
            if r1 == 0 and c1 == 7: self.castling_rights[2] = False
            if r1 == 0 and c1 == 0: self.castling_rights[3] = False

    def get_valid_moves(self):
        """Return all fully legal moves."""
        moves = self._pseudo_legal_moves()
        moving_side_white = self.white_to_move
        legal = []
        for move in moves:
            self.make_move(move)
            if not self._in_check(moving_side_white):
                legal.append(move)
            self.undo_move()
        if not legal:
            self.checkmate = self._in_check(self.white_to_move)
            self.stalemate = not self.checkmate
        return legal

    def _pseudo_legal_moves(self):
        moves = []
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p == '.': continue
                white = p.isupper()
                if white != self.white_to_move: continue
                u = p.upper()
                if u == 'P': moves += self._pawn_moves(r, c)
                elif u == 'N': moves += self._knight_moves(r, c)
                elif u == 'B': moves += self._slide(r, c, [(-1,-1),(-1,1),(1,-1),(1,1)])
                elif u == 'R': moves += self._slide(r, c, [(-1,0),(1,0),(0,-1),(0,1)])
                elif u == 'Q': moves += self._slide(r, c, [(-1,-1),(-1,1),(1,-1),(1,1),(-1,0),(1,0),(0,-1),(0,1)])
                elif u == 'K': moves += self._king_moves(r, c)
        return moves

    def _pawn_moves(self, r, c):
        moves = []
        p = self.board[r][c]
        d = -1 if p.isupper() else 1
        start = 6 if p.isupper() else 1
        prow  = 0 if p.isupper() else 7
        enemy = str.islower if p.isupper() else str.isupper
        promos = ['Q','R','B','N'] if p.isupper() else ['q','r','b','n']

        # Forward
        if 0 <= r+d < 8 and self.board[r+d][c] == '.':
            if r+d == prow:
                for pr in promos: moves.append(Move((r,c),(r+d,c),p,promotion=pr))
            else:
                moves.append(Move((r,c),(r+d,c),p))
                if r == start and self.board[r+2*d][c] == '.':
                    moves.append(Move((r,c),(r+2*d,c),p))
        # Captures
        for dc in [-1,1]:
            nr,nc = r+d,c+dc
            if 0<=nr<8 and 0<=nc<8:
                t = self.board[nr][nc]
                if t != '.' and enemy(t):
                    if nr == prow:
                        for pr in promos: moves.append(Move((r,c),(nr,nc),p,captured=t,promotion=pr))
                    else:
                        moves.append(Move((r,c),(nr,nc),p,captured=t))
                if self.en_passant_sq == (nr,nc):
                    ep = self.board[r][nc]
                    moves.append(Move((r,c),(nr,nc),p,captured=ep,is_en_passant=True))
        return moves

    def _knight_moves(self, r, c):
        moves = []
        p = self.board[r][c]
        enemy = str.islower if p.isupper() else str.isupper
        for dr,dc in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
            nr,nc = r+dr,c+dc
            if 0<=nr<8 and 0<=nc<8:
                t = self.board[nr][nc]
                if t == '.' or enemy(t):
                    moves.append(Move((r,c),(nr,nc),p,captured=t if t!='.' else None))
        return moves

    def _slide(self, r, c, dirs):
        moves = []
        p = self.board[r][c]
        enemy = str.islower if p.isupper() else str.isupper
        for dr,dc in dirs:
            nr,nc = r+dr,c+dc
            while 0<=nr<8 and 0<=nc<8:
                t = self.board[nr][nc]
                if t == '.':
                    moves.append(Move((r,c),(nr,nc),p))
                elif enemy(t):
                    moves.append(Move((r,c),(nr,nc),p,captured=t))
                    break
                else:
                    break
                nr+=dr; nc+=dc
        return moves

    def _king_moves(self, r, c):
        moves = []
        p = self.board[r][c]
        enemy = str.islower if p.isupper() else str.isupper
        for dr in [-1,0,1]:
            for dc in [-1,0,1]:
                if dr==0 and dc==0: continue
                nr,nc = r+dr,c+dc
                if 0<=nr<8 and 0<=nc<8:
                    t = self.board[nr][nc]
                    if t == '.' or enemy(t):
                        moves.append(Move((r,c),(nr,nc),p,captured=t if t!='.' else None))
        # Castling
        if not self._in_check(self.white_to_move):
            if p == 'K' and r==7 and c==4:
                if self.castling_rights[0] and self.board[7][5]=='.' and self.board[7][6]=='.':
                    if not self._attacked(7,5,False) and not self._attacked(7,6,False):
                        moves.append(Move((7,4),(7,6),'K',is_castling=True))
                if self.castling_rights[1] and self.board[7][3]=='.' and self.board[7][2]=='.' and self.board[7][1]=='.':
                    if not self._attacked(7,3,False) and not self._attacked(7,2,False):
                        moves.append(Move((7,4),(7,2),'K',is_castling=True))
            elif p == 'k' and r==0 and c==4:
                if self.castling_rights[2] and self.board[0][5]=='.' and self.board[0][6]=='.':
                    if not self._attacked(0,5,True) and not self._attacked(0,6,True):
                        moves.append(Move((0,4),(0,6),'k',is_castling=True))
                if self.castling_rights[3] and self.board[0][3]=='.' and self.board[0][2]=='.' and self.board[0][1]=='.':
                    if not self._attacked(0,3,True) and not self._attacked(0,2,True):
                        moves.append(Move((0,4),(0,2),'k',is_castling=True))
        return moves

    def _in_check(self, white):
        king = 'K' if white else 'k'
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == king:
                    return self._attacked(r, c, not white)
        return False

    def _attacked(self, r, c, by_white):
        atk = str.isupper if by_white else str.islower
        # Knight
        for dr,dc in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
            nr,nc=r+dr,c+dc
            if 0<=nr<8 and 0<=nc<8:
                p=self.board[nr][nc]
                if p!='.' and atk(p) and p.upper()=='N': return True
        # Rook/Queen
        for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr,nc=r+dr,c+dc
            while 0<=nr<8 and 0<=nc<8:
                p=self.board[nr][nc]
                if p!='.':
                    if atk(p) and p.upper() in ('R','Q'): return True
                    break
                nr+=dr; nc+=dc
        # Bishop/Queen
        for dr,dc in [(-1,-1),(-1,1),(1,-1),(1,1)]:
            nr,nc=r+dr,c+dc
            while 0<=nr<8 and 0<=nc<8:
                p=self.board[nr][nc]
                if p!='.':
                    if atk(p) and p.upper() in ('B','Q'): return True
                    break
                nr+=dr; nc+=dc
        # King
        for dr in [-1,0,1]:
            for dc in [-1,0,1]:
                if dr==0 and dc==0: continue
                nr,nc=r+dr,c+dc
                if 0<=nr<8 and 0<=nc<8:
                    p=self.board[nr][nc]
                    if p!='.' and atk(p) and p.upper()=='K': return True
        # Pawn
        pd = 1 if by_white else -1
        for dc in [-1,1]:
            nr,nc=r+pd,c+dc
            if 0<=nr<8 and 0<=nc<8:
                p=self.board[nr][nc]
                if p!='.' and atk(p) and p.upper()=='P': return True
        return False
