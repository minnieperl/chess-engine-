"""
Chess AI - Minimax with Alpha-Beta Pruning
Implements search algorithms for computer chess play.
"""

import random
from engine import PIECE_VALUES, PST

CHECKMATE_SCORE = 100000
STALEMATE_SCORE = 0


def evaluate_board(gs):
    """
    Static evaluation of board position.
    Positive = good for white, Negative = good for black.
    Uses material balance + piece-square table bonuses.
    """
    if gs.checkmate:
        return -CHECKMATE_SCORE if gs.white_to_move else CHECKMATE_SCORE
    if gs.stalemate:
        return STALEMATE_SCORE

    score = 0
    for r in range(8):
        for c in range(8):
            piece = gs.board[r][c]
            if piece == '.':
                continue

            # Material value
            score += PIECE_VALUES[piece]

            # Positional bonus from piece-square table
            p_upper = piece.upper()
            if p_upper in PST:
                table = PST[p_upper]
                if piece.isupper():  # White: read table normally (row 0 = rank 8)
                    score += table[r * 8 + c]
                else:                # Black: mirror vertically
                    score -= table[(7 - r) * 8 + c]

    return score


def order_moves(gs, moves):
    """
    Move ordering heuristic: captures first (MVV-LVA), then quiet moves.
    Better ordering dramatically improves alpha-beta pruning efficiency.
    """
    def move_score(move):
        score = 0
        if move.captured:
            # Most Valuable Victim - Least Valuable Attacker
            victim_val = abs(PIECE_VALUES.get(move.captured, 0))
            attacker_val = abs(PIECE_VALUES.get(move.piece, 100))
            score += 10 * victim_val - attacker_val
        if move.promotion:
            score += abs(PIECE_VALUES.get(move.promotion, 0))
        return score

    return sorted(moves, key=move_score, reverse=True)


def minimax(gs, depth, alpha, beta, maximizing):
    """
    Minimax algorithm with alpha-beta pruning.
    
    Args:
        gs: GameState
        depth: remaining search depth
        alpha: best score for maximizer
        beta: best score for minimizer
        maximizing: True if maximizing player (white)
    
    Returns:
        Best evaluation score found
    """
    valid_moves = gs.get_valid_moves()

    if depth == 0 or gs.checkmate or gs.stalemate:
        return evaluate_board(gs)

    valid_moves = order_moves(gs, valid_moves)

    if maximizing:
        max_eval = float('-inf')
        for move in valid_moves:
            gs.make_move(move)
            eval_score = minimax(gs, depth - 1, alpha, beta, False)
            gs.undo_move()
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break  # Beta cutoff
        return max_eval
    else:
        min_eval = float('inf')
        for move in valid_moves:
            gs.make_move(move)
            eval_score = minimax(gs, depth - 1, alpha, beta, True)
            gs.undo_move()
            min_eval = min(min_eval, eval_score)
            beta = min(beta, eval_score)
            if beta <= alpha:
                break  # Alpha cutoff
        return min_eval


def get_best_move(gs, depth=3):
    """
    Find the best move for the current player using Minimax + Alpha-Beta.
    
    Args:
        gs: GameState
        depth: search depth (higher = stronger but slower)
    
    Returns:
        Best Move object
    """
    valid_moves = gs.get_valid_moves()
    if not valid_moves:
        return None

    valid_moves = order_moves(gs, valid_moves)
    best_move = None
    maximizing = gs.white_to_move

    if maximizing:
        best_score = float('-inf')
        for move in valid_moves:
            gs.make_move(move)
            score = minimax(gs, depth - 1, float('-inf'), float('inf'), False)
            gs.undo_move()
            if score > best_score:
                best_score = score
                best_move = move
    else:
        best_score = float('inf')
        for move in valid_moves:
            gs.make_move(move)
            score = minimax(gs, depth - 1, float('-inf'), float('inf'), True)
            gs.undo_move()
            if score < best_score:
                best_score = score
                best_move = move

    return best_move


def get_random_move(gs):
    """Return a random legal move (used for easy difficulty)."""
    moves = gs.get_valid_moves()
    return random.choice(moves) if moves else None
