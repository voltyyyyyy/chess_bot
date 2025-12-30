from constants import *

# -----------------------------------------------------------------------------
# PIECE-SQUARE TABLES
# These tables map the 64 squares of the board to a bonus value.
# We define them for WHITE (who starts at the bottom, rows 6-7).
# We will mirror them for BLACK automatically.
#
# Layout: 0 is Top Left (a8), 63 is Bottom Right (h1)
# But visually, we define them from Top (Row 0) to Bottom (Row 7).
# -----------------------------------------------------------------------------

# Pawns should advance. They get huge bonuses for reaching the 7th rank (promotion soon).
# Row 0 (Top) is where White pawns promote.
pawntable = [
    0,  0,  0,  0,  0,  0,  0,  0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
    5,  5, 10, 25, 25, 10,  5,  5,
    0,  0,  0, 20, 20,  0,  0,  0,
    5, -5,-10,  0,  0,-10, -5,  5,
    5, 10, 10,-20,-20, 10, 10,  5,
    0,  0,  0,  0,  0,  0,  0,  0
]

# Knights want to be in the center (d4, d5, e4, e5).
# They are bad on the edges (-50).
knightstable = [
    -50,-40,-30,-30,-30,-30,-40,-50,
    -40,-20,  0,  0,  0,  0,-20,-40,
    -30,  0, 10, 15, 15, 10,  0,-30,
    -30,  5, 15, 20, 20, 15,  5,-30,
    -30,  0, 15, 20, 20, 15,  0,-30,
    -30,  5, 10, 15, 15, 10,  5,-30,
    -40,-20,  0,  5,  5,  0,-20,-40,
    -50,-40,-30,-30,-30,-30,-40,-50
]

# Bishops are generally good on diagonals.
bishopstable = [
    -20,-10,-10,-10,-10,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5, 10, 10,  5,  0,-10,
    -10,  5,  5, 10, 10,  5,  5,-10,
    -10,  0, 10, 10, 10, 10,  0,-10,
    -10, 10, 10, 10, 10, 10, 10,-10,
    -10,  5,  0,  0,  0,  0,  5,-10,
    -20,-10,-10,-10,-10,-10,-10,-20
]

# Rooks are great on the 7th rank (Row 1) and generally okay elsewhere.
rookstable = [
    0,  0,  0,  0,  0,  0,  0,  0,
    5, 10, 10, 10, 10, 10, 10,  5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    0,  0,  0,  5,  5,  0,  0,  0
]

# Queens mostly just want to be active, but not too reckless.
queenstable = [
    -20,-10,-10, -5, -5,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5,  5,  5,  5,  0,-10,
    -5,   0,  5,  5,  5,  5,  0, -5,
    0,    0,  5,  5,  5,  5,  0, -5,
    -10,  5,  5,  5,  5,  5,  0,-10,
    -10,  0,  5,  0,  0,  0,  0,-10,
    -20,-10,-10, -5, -5,-10,-10,-20
]

# Kings want to stay in the corners (g1, b1) during the middle game.
kingstable = [
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -20,-30,-30,-40,-40,-30,-30,-20,
    -10,-20,-20,-20,-20,-20,-20,-10,
    20, 20,  0,  0,  0,  0, 20, 20,
    20, 30, 10,  0,  0, 10, 30, 20
]

def evaluate_board(board):
    """
    Calculates the score of the board.
    White = Positive, Black = Negative.
    """
    if board is None:
        return 0
        
    score = 0
    
    # Material Weights (Multiplied by 10 or 100 to make integers easier to read)
    # Pawn: 100, Knight: 320, Bishop: 330, Rook: 500, Queen: 900
    # We use integers because they are faster than floats.
    
    for i in range(64):
        piece = board[i]
        if piece == 0:
            continue
            
        piece_type = abs(piece)
        
        # 1. Base Material Score
        # ----------------------
        value = 0
        if piece_type == wP: value = 100
        elif piece_type == wN: value = 320
        elif piece_type == wB: value = 330
        elif piece_type == wR: value = 500
        elif piece_type == wQ: value = 900
        elif piece_type == wK: value = 20000 
        
        # 2. Positional Score (Piece-Square Tables)
        # -----------------------------------------
        # We need to handle White vs Black orientation.
        # White pieces use the index 'i' directly (tables are built for White).
        # Black pieces need the MIRRORED index (63 - i) because they play from top down.
        
        pst_value = 0
        
        if piece > 0: # WHITE PIECE
            if piece_type == wP: pst_value = pawntable[i]
            elif piece_type == wN: pst_value = knightstable[i]
            elif piece_type == wB: pst_value = bishopstable[i]
            elif piece_type == wR: pst_value = rookstable[i]
            elif piece_type == wQ: pst_value = queenstable[i]
            elif piece_type == wK: pst_value = kingstable[i]
            
            score += value + pst_value
            
        else: # BLACK PIECE
            # We mirror the index: square 0 becomes 63, square 8 becomes 55, etc.
            mirror_index = 63 - i
            
            if piece_type == wP: pst_value = pawntable[mirror_index]
            elif piece_type == wN: pst_value = knightstable[mirror_index]
            elif piece_type == wB: pst_value = bishopstable[mirror_index]
            elif piece_type == wR: pst_value = rookstable[mirror_index]
            elif piece_type == wQ: pst_value = queenstable[mirror_index]
            elif piece_type == wK: pst_value = kingstable[mirror_index]
            
            score -= value + pst_value
            
    return score