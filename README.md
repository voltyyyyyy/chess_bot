# Chess Engine

A fully-featured console-based chess engine written in Python with an intelligent AI opponent using the Minimax algorithm with Alpha-Beta pruning.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Technical Details](#technical-details)
- [Installation](#installation)
- [Usage](#usage)
- [AI Implementation](#ai-implementation)
- [Testing](#testing)
- [Project Structure](#project-structure)

## ✨ Features

### Complete Chess Rules

- ✅ Standard piece movements (Pawn, Knight, Bishop, Rook, Queen, King)
- ✅ Castling (Kingside and Queenside)
- ✅ En Passant captures
- ✅ Pawn promotion (automatic to Queen)
- ✅ Check, Checkmate, and Stalemate detection
- ✅ Pin detection (pieces cannot move if they expose the King)
- ✅ Move validation and legality checking

### AI Capabilities

- ✅ Minimax algorithm with Alpha-Beta pruning
- ✅ Quiescence search to prevent horizon effect
- ✅ Dynamic search depth based on game phase
- ✅ Move ordering using MVV-LVA heuristic
- ✅ Opening book with major chess openings
- ✅ Piece-Square Tables for positional evaluation

### Technical Features

- ✅ 1D array board representation (64 squares)
- ✅ Efficient move generation
- ✅ Undo/redo functionality
- ✅ Comprehensive unit tests

## 🏗️ Architecture

### Board Representation

The chess board is represented as a **1D list of 64 integers** (0-63), where:

- Index 0 is the top-left corner (a8)
- Index 63 is the bottom-right corner (h1)
- Positive integers = White pieces
- Negative integers = Black pieces
- 0 = Empty square

**Piece Values:**

- Pawn: 1/100
- Knight: 2/320
- Bishop: 3/330
- Rook: 4/500
- Queen: 5/900
- King: 6/20000

### Core Classes

#### `GameState`

Manages the complete game state including:

- Board position (64-element array)
- Turn indicator (White/Black)
- Move history log
- En passant target square
- Castling rights for both sides
- King locations for efficiency
- Move generation and validation
- Special move handling (castling, en passant, promotion)

#### `Move`

Represents a single chess move:

- Start and end squares (0-63 indices)
- Piece moved and captured
- Special move flags (promotion, en passant, castling)
- Unique move ID for hashing and comparison
- Chess notation conversion (e.g., "e2e4")

#### `CastlingRights`

Tracks castling permissions:

- White Kingside (wks)
- White Queenside (wqs)
- Black Kingside (bks)
- Black Queenside (bqs)

## 🔧 Technical Details

### Move Generation Algorithm

1. **Generate All Possible Moves**: For each piece of the current player's color, generate all legal moves based on piece movement rules.

2. **Filter Valid Moves**: Remove moves that leave the King in check by:

   - Making the move temporarily
   - Checking if the King is under attack
   - Undoing the move if illegal

3. **Special Move Handling**:
   - **Castling**: Only allowed if:
     - King and relevant Rook haven't moved
     - Path is clear of pieces
     - King is not in check
     - Squares King passes through are not attacked
   - **En Passant**: Only possible immediately after opponent's pawn double-push
   - **Promotion**: Automatic promotion to Queen on last rank

### Evaluation Function

The AI evaluates positions using two components:

#### 1. Material Score

- Pawn: 100
- Knight: 320
- Bishop: 330
- Rook: 500
- Queen: 900
- King: 20000

#### 2. Positional Score (Piece-Square Tables)

Each piece type has a predefined 8x8 table assigning bonus/penalty values based on square location. These tables are defined for White and mirrored for Black.

**Example - Knight Table**:

```
-50 -40 -30 -30 -30 -30 -40 -50
-40 -20   0   0   0   0 -20 -40
-30   0  10  15  15  10   0 -30
-30   5  15  20  20  15   5 -30
-30   0  15  20  20  15   0 -30
-30   5  10  15  15  10   5 -30
-40 -20   0   5   5   0 -20 -40
-50 -40 -30 -30 -30 -30 -40 -50
```

Knights receive bonuses for center squares and penalties for edges.

## 🤖 AI Implementation

### Search Algorithm

The AI uses **Minimax with Alpha-Beta Pruning** to find the best move:

#### Alpha-Beta Pruning

- **Alpha**: Best score White (maximizer) can guarantee
- **Beta**: Best score Black (minimizer) can guarantee
- Prunes branches that are guaranteed to be worse than already-found moves

#### Dynamic Search Depth

Based on the number of pieces on the board:

| Game Phase | Piece Count | Search Depth |
| ---------- | ----------- | ------------ |
| Endgame    | ≤6          | 5            |
| Late Game  | ≤12         | 4            |
| Middlegame | >12         | 3            |

#### Quiescence Search

Extends search at leaf nodes to only consider captures, preventing the "horizon effect" where the AI makes poor moves because it can't see immediate capture sequences.

#### Move Ordering (MVV-LVA)

Moves are sorted using **Most Valuable Victim - Least Valuable Aggressor** heuristic:

- Captures of valuable pieces with low-value attackers are examined first
- Increases alpha-beta pruning efficiency
- Example: Pawn captures Queen (high priority) vs Queen captures Pawn (low priority)

#### Opening Book

Hard-coded opening moves for the first 8-10 moves covering:

- Open Games (Ruy Lopez, Italian Game)
- Sicilian Defense
- French Defense
- Caro-Kann Defense
- Queen's Gambit
- Indian Defenses (King's Indian, Nimzo-Indian)

This provides strong, principled opening play without calculation.

### Example AI Thinking Process

```
Middlegame (32 pieces). Searching Depth 3...
AI Thinking at Depth 3...
AI played: e2e4
```

## 📦 Installation

### Prerequisites

- Python 3.6 or higher

### Setup

1. Clone the repository:

```bash
git clone https://github.com/voltyyyyyy/chess_bot.git
cd chess_bot
```

2. No external dependencies required! Uses only Python standard library.

## 🎮 Usage

### Running the Game

```bash
python main.py
```

### How to Play

1. **You play as White** (the AI plays as Black)
2. **Enter moves in algebraic notation** (e.g., `e2e4`, `e7e5`)
3. **Type 'quit'** to exit the game

### Example Game Session

```
---------------------------------------
      CHESS ENGINE - CONSOLE MODE
---------------------------------------
Instructions:
 - Type moves as 'start' and 'end' coordinates (e.g., e2e4)
 - Type 'quit' to exit
 - You are playing as WHITE.
---------------------------------------
  a b c d e f g h
 +-----------------+
8|♜ ♞ ♝ ♛ ♚ ♝ ♞ ♜|8
7|♟ ♟ ♟ ♟ ♟ ♟ ♟ ♟|7
6| .  .  .  .  .  .  .  . |6
5| .  .  .  .  .  .  .  . |5
4| .  .  .  .  .  .  .  . |4
3| .  .  .  .  .  .  .  . |3
2|♙ ♙ ♙ ♙ ♙ ♙ ♙ ♙|2
1|♖ ♘ ♗ ♕ ♔ ♗ ♘ ♖|1
 +-----------------+
  a b c d e f g h
Turn: White

Enter your move (e.g., e2e4): e2e4

AI is thinking...
AI played: e7e5
...
```

## 🧪 Testing

The project includes comprehensive unit tests covering:

- Initial board setup
- Knight movement
- Pawn mechanics (single/double push, captures)
- En Passant logic
- Castling mechanics
- Pin detection

### Running Tests

```bash
python tests.py
```

### Test Coverage

| Test Category            | Description                               |
| ------------------------ | ----------------------------------------- |
| `test_initial_setup`     | Verifies standard starting position       |
| `test_knight_moves`      | Validates knight's L-shaped movement      |
| `test_pawn_mechanics`    | Tests pawn pushes, double-moves, captures |
| `test_en_passant`        | Complex en passant capture and undo       |
| `test_castling_kingside` | Castling execution and undo               |
| `test_pin_logic`         | Absolute pin prevents illegal moves       |

## 📁 Project Structure

```
chess_bot/
├── main.py           # Entry point, game loop, console UI
├── gamestate.py      # Core game logic, move generation
├── MoveFinder.py     # AI implementation (Minimax, Alpha-Beta)
├── evaluation.py     # Position evaluation functions
├── opening_book.py   # Hard-coded opening moves
├── constants.py      # Piece constants, board dimensions
├── tests.py          # Unit tests
└── README.md         # This file
```

### File Descriptions

#### `main.py`

- Console interface
- Game loop
- Move input parsing
- Human-AI turn management
- Game over detection

#### `gamestate.py`

- Board representation
- Move generation for all piece types
- Valid move filtering (check detection)
- Special move logic (castling, en passant, promotion)
- Undo/redo functionality
- Square attack detection

#### `MoveFinder.py`

- AI decision making
- Minimax with Alpha-Beta pruning
- Quiescence search
- Move ordering (MVV-LVA)
- Opening book integration
- Dynamic depth adjustment

#### `evaluation.py`

- Static board evaluation
- Material counting
- Piece-Square Tables for positional play
- Score calculation (White positive, Black negative)

#### `opening_book.py`

- Dictionary-based opening book
- Coverage of major opening lines
- Move history matching
- Easy to extend with new lines

#### `constants.py`

- Piece integer representations
- Board dimensions
- Piece symbol mappings for display

## 🚀 Future Enhancements

Potential improvements for the project:

- [ ] GUI implementation (PyGame or similar)
- [ ] Time control support
- [ ] Additional piece promotion options (Knight, Bishop, Rook)
- [ ] Transposition tables for memoization
- [ ] Bitboard representation for performance
- [ ] Endgame tablebases
- [ ] Adjustable AI difficulty levels
- [ ] PGN import/export
- [ ] Move validation notation (SAN - e.g., "Nf3" instead of "g1f3")

## 📝 License

This project is open source and available under the MIT License.

## 👤 Author

Created and maintained by voltyyyyyy

## 🙏 Acknowledgments

- Chess algorithm concepts inspired by various chess programming resources
- Piece-Square Tables based on standard chess engine evaluation practices
- Opening moves based on established chess opening theory

---

**Enjoy the game! ♟️**
