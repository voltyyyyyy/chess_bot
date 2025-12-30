"""
holds our magic numbers and constants
"""
# Screen dimensions (we will use these later for graphics)
WIDTH = 512
HEIGHT = 512
DIMENSION = 8  # Chess board is 8x8
SQ_SIZE = WIDTH // DIMENSION

# --- PIECE REPRESENTATION ---
# We use integers because comparing numbers is faster than comparing strings.
# Positive = White, Negative = Black, 0 = Empty

EMPTY = 0

# White Pieces
wP = 1  # Pawn
wN = 2  # Knight
wB = 3  # Bishop
wR = 4  # Rook
wQ = 5  # Queen
wK = 6  # King

# Black Pieces (Same values, but negative)
bP = -1
bN = -2
bB = -3
bR = -4
bQ = -5
bK = -6

# A dictionary to map our internal numbers to human-readable characters
# This helps us print the board to the console for debugging.
# key is the integer numbers
PIECE_SYMBOLS = {
    wP: '♙', wN: '♘', wB: '♗', wR: '♖', wQ: '♕', wK: '♔',
    bP: '♟', bN: '♞', bB: '♝', bR: '♜', bQ: '♛', bK: '♚',
    EMPTY: '.' 
}