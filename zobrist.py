"""
Zobrist Hashing for Transposition Table
Generates random bitstrings for each piece on each square
"""
import random

# 64-bit random numbers for Zobrist hashing
ZobristPiece = [[[0 for _ in range(13)] for _ in range(8)] for _ in range(8)]  # [square][piece]
ZobristWhiteToMove = 0
ZobristEnPassant = [0] * 8  # File-based en passant
ZobristCastling = [0] * 4   # [White King-side, White Queen-side, Black King-side, Black Queen-side]

def init_zobrist():
    """Initialize all Zobrist hash keys with random 64-bit values"""
    global ZobristWhiteToMove, ZobristEnPassant, ZobristCastling
    
    random.seed(0xCBF29CE484222325)  # Fixed seed for reproducibility
    
    # Initialize piece hashes
    for row in range(8):
        for col in range(8):
            for piece in range(13):
                # Pieces: 0-12 (0=empty, 1-6=white, 7-12=black)
                ZobristPiece[row][col][piece] = random.getrandbits(64)
    
    # Side to move
    ZobristWhiteToMove = random.getrandbits(64)
    
    # En passant (by file)
    for file in range(8):
        ZobristEnPassant[file] = random.getrandbits(64)
    
    # Castling rights
    for i in range(4):
        ZobristCastling[i] = random.getrandbits(64)

# Initialize on import
init_zobrist()

def compute_zobrist_key(board, white_to_move, en_passant_target, castling_rights):
    """
    Compute the Zobrist hash key for the current position
    
    Args:
        board: 64-element list representing the board
        white_to_move: boolean indicating whose turn it is
        en_passant_target: square index (0-63) or None
        castling_rights: CastlingRights object
    
    Returns:
        64-bit integer hash key
    """
    key = 0
    
    # Hash all pieces
    for sq in range(64):
        piece = board[sq]
        if piece != 0:
            # Map piece value to Zobrist index
            # White pieces: wP=1, wN=2, wB=3, wR=4, wQ=5, wK=6
            # Black pieces: bP=-1, bN=-2, etc.
            # Zobrist indices: 0=empty, 1-6=white, 7-12=black
            if piece > 0:  # White piece
                piece_idx = piece
            else:  # Black piece
                piece_idx = abs(piece) + 6
            
            row = sq // 8
            col = sq % 8
            key ^= ZobristPiece[row][col][piece_idx]
    
    # Hash side to move
    if white_to_move:
        key ^= ZobristWhiteToMove
    
    # Hash en passant target
    if en_passant_target is not None:
        file = en_passant_target % 8
        key ^= ZobristEnPassant[file]
    
    # Hash castling rights
    if castling_rights.wks:
        key ^= ZobristCastling[0]
    if castling_rights.wqs:
        key ^= ZobristCastling[1]
    if castling_rights.bks:
        key ^= ZobristCastling[2]
    if castling_rights.bqs:
        key ^= ZobristCastling[3]
    
    return key

# Piece mapping for Zobrist hashing
PIECE_TO_ZOBRIST = {
    0: 0,   # Empty
    1: 1,   # wP
    2: 2,   # wN
    3: 3,   # wB
    4: 4,   # wR
    5: 5,   # wQ
    6: 6,   # wK
    -1: 7,  # bP
    -2: 8,  # bN
    -3: 9,  # bB
    -4: 10, # bR
    -5: 11, # bQ
    -6: 12, # bK
}
