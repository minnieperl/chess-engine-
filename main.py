"""
Chess Engine - Main GUI
Interactive chess game using Pygame with Minimax AI opponent.

Controls:
  - Click a piece to select it (green highlight)
  - Click a highlighted square to move
  - R: Reset game
  - U: Undo last move
  - 1/2/3: Set AI difficulty (Easy/Medium/Hard)
  - ESC: Quit
"""

import sys
import pygame
import threading
from engine import GameState, Move
from ai import get_best_move, get_random_move

# --- Constants ---
WIDTH, HEIGHT = 640, 720
BOARD_SIZE = 640
SQ_SIZE = BOARD_SIZE // 8
FPS = 60

# Colors
LIGHT_SQ    = (240, 217, 181)
DARK_SQ     = (181, 136, 99)
HIGHLIGHT   = (130, 151, 105, 180)
LAST_MOVE   = (205, 210, 106, 160)
CHECK_RED   = (220, 50, 50, 160)
PANEL_BG    = (30, 30, 30)
TEXT_COLOR  = (220, 220, 220)
ACCENT      = (130, 151, 105)
WHITE       = (255, 255, 255)
BLACK       = (0, 0, 0)

PIECE_UNICODE = {
    'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
    'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟',
}

DIFFICULTY = {1: ('Easy', 1), 2: ('Medium', 3), 3: ('Hard', 4)}


def draw_board(screen, gs, selected_sq, valid_moves, last_move, fonts):
    """Draw the chessboard, pieces, and all highlights."""
    # Board squares
    for r in range(8):
        for c in range(8):
            color = LIGHT_SQ if (r + c) % 2 == 0 else DARK_SQ
            pygame.draw.rect(screen, color, (c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

    # Last move highlight
    if last_move:
        surf = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
        surf.fill(LAST_MOVE)
        for sq in [last_move.from_sq, last_move.to_sq]:
            screen.blit(surf, (sq[1] * SQ_SIZE, sq[0] * SQ_SIZE))

    # Check highlight
    if gs._in_check(gs.white_to_move):
        king = 'K' if gs.white_to_move else 'k'
        for r in range(8):
            for c in range(8):
                if gs.board[r][c] == king:
                    surf = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
                    surf.fill(CHECK_RED)
                    screen.blit(surf, (c * SQ_SIZE, r * SQ_SIZE))

    # Selected square + valid move dots
    if selected_sq:
        r, c = selected_sq
        surf = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
        surf.fill(HIGHLIGHT)
        screen.blit(surf, (c * SQ_SIZE, r * SQ_SIZE))
        for move in valid_moves:
            if move.from_sq == selected_sq:
                mr, mc = move.to_sq
                dot_surf = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
                if gs.board[mr][mc] != '.':  # Capture circle
                    pygame.draw.circle(dot_surf, (100, 100, 100, 120),
                                       (SQ_SIZE//2, SQ_SIZE//2), SQ_SIZE//2 - 4, 6)
                else:  # Quiet move dot
                    pygame.draw.circle(dot_surf, (100, 100, 100, 100),
                                       (SQ_SIZE//2, SQ_SIZE//2), SQ_SIZE//6)
                screen.blit(dot_surf, (mc * SQ_SIZE, mr * SQ_SIZE))

    # Pieces
    piece_font = fonts['piece']
    for r in range(8):
        for c in range(8):
            piece = gs.board[r][c]
            if piece != '.':
                symbol = PIECE_UNICODE[piece]
                color = (255, 255, 255) if piece.isupper() else (30, 30, 30)
                # Shadow
                shadow = piece_font.render(symbol, True, (80, 80, 80))
                screen.blit(shadow, (c * SQ_SIZE + 11, r * SQ_SIZE + 11))
                # Piece
                text = piece_font.render(symbol, True, color)
                screen.blit(text, (c * SQ_SIZE + 10, r * SQ_SIZE + 10))

    # Rank/file labels
    label_font = fonts['label']
    for i in range(8):
        # Ranks
        color = DARK_SQ if i % 2 == 0 else LIGHT_SQ
        rank_label = label_font.render(str(8 - i), True, color)
        screen.blit(rank_label, (2, i * SQ_SIZE + 4))
        # Files
        color = DARK_SQ if (i + 7) % 2 == 0 else LIGHT_SQ
        file_label = label_font.render('abcdefgh'[i], True, color)
        screen.blit(file_label, (i * SQ_SIZE + SQ_SIZE - 12, BOARD_SIZE - 16))


def draw_panel(screen, gs, diff_level, ai_thinking, fonts):
    """Draw the info panel below the board."""
    pygame.draw.rect(screen, PANEL_BG, (0, BOARD_SIZE, WIDTH, HEIGHT - BOARD_SIZE))

    diff_name = DIFFICULTY[diff_level][0]
    turn_text = "White's Turn" if gs.white_to_move else "Black's Turn (AI)"

    if gs.checkmate:
        winner = "Black wins!" if gs.white_to_move else "White wins!"
        status = f"Checkmate — {winner}"
    elif gs.stalemate:
        status = "Stalemate — Draw!"
    elif ai_thinking:
        status = "AI is thinking..."
    elif gs._in_check(gs.white_to_move):
        status = f"{turn_text}  ⚠ Check!"
    else:
        status = turn_text

    status_surf = fonts['status'].render(status, True, TEXT_COLOR)
    screen.blit(status_surf, (12, BOARD_SIZE + 10))

    controls = f"[R] Reset   [U] Undo   [1/2/3] Difficulty: {diff_name}   [ESC] Quit"
    ctrl_surf = fonts['ctrl'].render(controls, True, (160, 160, 160))
    screen.blit(ctrl_surf, (12, BOARD_SIZE + 42))

    moves_text = f"Moves: {len(gs.move_log)}"
    m_surf = fonts['ctrl'].render(moves_text, True, ACCENT)
    screen.blit(m_surf, (WIDTH - 90, BOARD_SIZE + 10))


def get_sq_from_mouse(pos):
    x, y = pos
    if y >= BOARD_SIZE:
        return None
    return (y // SQ_SIZE, x // SQ_SIZE)


def promotion_dialog(screen, white_turn, fonts):
    """Show a promotion piece selection dialog."""
    options = ['Q', 'R', 'B', 'N'] if white_turn else ['q', 'r', 'b', 'n']
    labels  = ['Queen', 'Rook', 'Bishop', 'Knight']
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    box_w, box_h = 300, 180
    bx = (WIDTH - box_w) // 2
    by = (HEIGHT - box_h) // 2
    pygame.draw.rect(screen, (50, 50, 50), (bx, by, box_w, box_h), border_radius=10)
    pygame.draw.rect(screen, ACCENT, (bx, by, box_w, box_h), 2, border_radius=10)

    title = fonts['status'].render("Promote Pawn", True, WHITE)
    screen.blit(title, (bx + 70, by + 10))

    rects = []
    for i, (opt, lbl) in enumerate(zip(options, labels)):
        btn_x = bx + 10 + i * 70
        btn_y = by + 50
        btn_rect = pygame.Rect(btn_x, btn_y, 65, 110)
        pygame.draw.rect(screen, (80, 80, 80), btn_rect, border_radius=6)
        sym = fonts['promo'].render(PIECE_UNICODE[opt], True,
                                    WHITE if white_turn else (30, 30, 30))
        screen.blit(sym, (btn_x + 12, btn_y + 5))
        name = fonts['ctrl'].render(lbl, True, TEXT_COLOR)
        screen.blit(name, (btn_x + (65 - name.get_width())//2, btn_y + 80))
        rects.append((btn_rect, opt))

    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                for rect, opt in rects:
                    if rect.collidepoint(event.pos):
                        return opt
        pygame.time.Clock().tick(30)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Chess Engine")
    clock = pygame.time.Clock()

    # Load fonts (fall back to system fonts)
    try:
        piece_font  = pygame.font.SysFont("segoeuisymbol", 52)
        promo_font  = pygame.font.SysFont("segoeuisymbol", 44)
    except:
        piece_font  = pygame.font.SysFont("symbola", 52)
        promo_font  = pygame.font.SysFont("symbola", 44)

    fonts = {
        'piece':  piece_font,
        'promo':  promo_font,
        'label':  pygame.font.SysFont("consolas", 13),
        'status': pygame.font.SysFont("segoeui", 18, bold=True),
        'ctrl':   pygame.font.SysFont("segoeui", 14),
    }

    gs = GameState()
    valid_moves = gs.get_valid_moves()
    selected_sq = None
    last_move = None
    diff_level = 2
    ai_thinking = False
    ai_move_result = [None]

    def ai_thread_fn():
        _, depth = DIFFICULTY[diff_level]
        move = get_best_move(gs, depth) if diff_level > 1 else get_random_move(gs)
        ai_move_result[0] = move

    running = True
    while running:
        human_turn = gs.white_to_move

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    gs = GameState()
                    valid_moves = gs.get_valid_moves()
                    selected_sq = None
                    last_move = None
                    ai_thinking = False
                elif event.key == pygame.K_u and not ai_thinking:
                    # Undo two moves (player + AI)
                    gs.undo_move()
                    if gs.move_log:
                        gs.undo_move()
                    valid_moves = gs.get_valid_moves()
                    selected_sq = None
                    last_move = gs.move_log[-1] if gs.move_log else None
                elif event.key == pygame.K_1:
                    diff_level = 1
                elif event.key == pygame.K_2:
                    diff_level = 2
                elif event.key == pygame.K_3:
                    diff_level = 3

            elif event.type == pygame.MOUSEBUTTONDOWN and human_turn and not ai_thinking:
                if not gs.checkmate and not gs.stalemate:
                    sq = get_sq_from_mouse(event.pos)
                    if sq is None:
                        continue
                    r, c = sq

                    if selected_sq is None:
                        if gs.board[r][c] != '.' and gs.board[r][c].isupper() == gs.white_to_move:
                            selected_sq = sq
                    else:
                        # Try to find matching move
                        matched = None
                        for move in valid_moves:
                            if move.from_sq == selected_sq and move.to_sq == sq:
                                # Handle promotion
                                if move.promotion:
                                    promo = promotion_dialog(screen, gs.white_to_move, fonts)
                                    if move.promotion.upper() == promo.upper():
                                        matched = move
                                        break
                                else:
                                    matched = move
                                    break

                        if matched:
                            gs.make_move(matched)
                            last_move = matched
                            valid_moves = gs.get_valid_moves()
                            selected_sq = None
                            # Trigger AI
                            if not gs.checkmate and not gs.stalemate:
                                ai_thinking = True
                                ai_move_result[0] = None
                                t = threading.Thread(target=ai_thread_fn, daemon=True)
                                t.start()
                        else:
                            # Re-select if clicking own piece
                            if gs.board[r][c] != '.' and gs.board[r][c].isupper() == gs.white_to_move:
                                selected_sq = sq
                            else:
                                selected_sq = None

        # Apply AI move when ready
        if ai_thinking and ai_move_result[0] is not None:
            move = ai_move_result[0]
            if move:
                gs.make_move(move)
                last_move = move
                valid_moves = gs.get_valid_moves()
            ai_thinking = False
            ai_move_result[0] = None

        # Draw
        screen.fill(BLACK)
        draw_board(screen, gs, selected_sq, valid_moves, last_move, fonts)
        draw_panel(screen, gs, diff_level, ai_thinking, fonts)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
