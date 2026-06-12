# ♟️ Chess Engine

A Python chess engine with a Minimax AI opponent and interactive Pygame GUI.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![Pygame](https://img.shields.io/badge/Pygame-2.1+-green?logo=pygame)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## Features

- **Complete rule implementation** — legal move generation for all pieces including castling, en passant, and pawn promotion
- **Check / Checkmate / Stalemate detection** — full game-end logic
- **Minimax AI with Alpha-Beta Pruning** — configurable search depth (1–4 ply)
- **Move ordering heuristic** — MVV-LVA (Most Valuable Victim – Least Valuable Attacker) for faster pruning
- **Piece-square tables** — positional evaluation for all 6 piece types
- **Interactive GUI** — piece highlights, legal move dots, last-move shading, check highlight
- **Promotion dialog** — choose Q / R / B / N on pawn promotion
- **Threaded AI** — UI stays responsive while AI calculates

---

## Project Structure

```
chess_engine/
├── engine.py          # Core: board, move generation, game state
├── ai.py              # Minimax + Alpha-Beta + evaluation
├── main.py            # Pygame GUI and game loop
├── test_engine.py     # Unit tests
├── requirements.txt
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.8+
- pip

### Installation

```bash
git clone https://github.com/YOUR_USERNAME/chess-engine.git
cd chess-engine
pip install -r requirements.txt
```

### Run the Game

```bash
python main.py
```

### Run Tests

```bash
python -m pytest test_engine.py -v
# or
python test_engine.py
```

---

## Controls

| Key / Action | Effect |
|---|---|
| Click piece | Select it |
| Click highlighted square | Move piece |
| `R` | Reset game |
| `U` | Undo last 2 moves (yours + AI) |
| `1` | Difficulty: Easy (random) |
| `2` | Difficulty: Medium (depth 3) |
| `3` | Difficulty: Hard (depth 4) |
| `ESC` | Quit |

---

## How It Works

### Move Generation (`engine.py`)

The `GameState` class tracks the full board as an 8×8 list. Move generation is two-stage:

1. **Pseudo-legal moves** — generate all candidate moves for each piece type without checking for self-check
2. **Legal filter** — for each candidate, make the move, check if own king is attacked, undo

Special rules handled:
- **En passant** — tracked via `en_passant_sq` updated on every double pawn push
- **Castling** — rights tracked as `[WK, WQ, BK, BQ]` booleans, updated on king/rook moves; path and square safety are verified
- **Promotion** — generates 4 candidate moves (Q/R/B/N) for each promoting pawn

### AI (`ai.py`)

```
minimax(depth, α, β, maximizing)
  ├── Base case: depth=0 or terminal → evaluate_board()
  ├── Maximizing (White): pick highest score, update α
  └── Minimizing (Black): pick lowest score, update β
      └── Prune when β ≤ α
```

**Evaluation function:**
- Material balance (standard piece values)
- Piece-square table bonuses (encourages central control, king safety, etc.)

**Move ordering** (improves pruning efficiency):
- Captures sorted by MVV-LVA: high-value captures first
- Promotions given bonus score

### Complexity

| Depth | Approx. nodes | Typical time |
|---|---|---|
| 1 | ~30 | instant |
| 2 | ~900 | < 0.1s |
| 3 | ~27,000 | ~0.5s |
| 4 | ~800,000 | ~5s |

Alpha-beta pruning reduces this by ~50–70% in practice.

---

## Tech Stack

- **Python** — core engine logic
- **Pygame** — rendering, event handling, GUI
- **Threading** — non-blocking AI computation
- **unittest** — test suite

---

## Future Improvements

- [ ] Iterative deepening + time-based search
- [ ] Transposition table (Zobrist hashing)
- [ ] Opening book
- [ ] Quiescence search (avoid horizon effect)
- [ ] Two-player mode (Human vs Human)
- [ ] PGN import/export

---

## License

MIT — free to use, modify, and distribute.
