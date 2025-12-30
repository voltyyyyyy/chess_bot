"""
A library of hard-coded opening moves.
Includes major lines for Ruy Lopez, Sicilian, French, Caro-Kann, Queen's Gambit, and Indian Defenses.
"""

book = {
    # ==========================================
    #             STARTING MOVES
    # ==========================================
    # White's preferred start: King's Pawn
    (): "e2e4", 

    # ==========================================
    #        RESPONSES TO E4 (AS BLACK)
    # ==========================================
    # Main Line: e4 -> e5
    ("e2e4",): "e7e5",
    
    # Sicilian Defense (Aggressive): Uncomment below to switch Black's style
    # ("e2e4",): "c7c5",
    
    # French Defense (Solid):
    # ("e2e4",): "e7e6",
    
    # Caro-Kann (Solid):
    # ("e2e4",): "c7c6",

    # ==========================================
    #        OPEN GAMES (1. e4 e5)
    # ==========================================
    # White attacks with Knight
    ("e2e4", "e7e5"): "g1f3",
    
    # Black defends
    ("e2e4", "e7e5", "g1f3"): "b8c6",

    # --- SPLIT: Ruy Lopez vs Italian Game ---
    
    # 1. THE RUY LOPEZ (Spanish Game) - f1b5
    ("e2e4", "e7e5", "g1f3", "b8c6"): "f1b5",
    ("e2e4", "e7e5", "g1f3", "b8c6", "f1b5"): "a7a6", # Morphy Defense
    ("e2e4", "e7e5", "g1f3", "b8c6", "f1b5", "a7a6"): "b5a4", # Ba4 retreat
    ("e2e4", "e7e5", "g1f3", "b8c6", "f1b5", "a7a6", "b5a4"): "g8f6", # Knight develops
    ("e2e4", "e7e5", "g1f3", "b8c6", "f1b5", "a7a6", "b5a4", "g8f6"): "e1g1", # Castles

    # 2. THE ITALIAN GAME - f1c4 (Alternative to Ruy Lopez)
    # ("e2e4", "e7e5", "g1f3", "b8c6"): "f1c4",
    ("e2e4", "e7e5", "g1f3", "b8c6", "f1c4"): "f8c5", # Giuoco Piano
    ("e2e4", "e7e5", "g1f3", "b8c6", "f1c4", "f8c5"): "c2c3",
    ("e2e4", "e7e5", "g1f3", "b8c6", "f1c4", "f8c5", "c2c3"): "g8f6",

    # ==========================================
    #        SICILIAN DEFENSE (1. e4 c5)
    # ==========================================
    # If opponent plays Sicilian, White plays Open Sicilian (d4)
    ("e2e4", "c7c5"): "g1f3",
    ("e2e4", "c7c5", "g1f3"): "d7d6",
    ("e2e4", "c7c5", "g1f3", "d7d6"): "d2d4",
    ("e2e4", "c7c5", "g1f3", "d7d6", "d2d4"): "c5d4",
    ("e2e4", "c7c5", "g1f3", "d7d6", "d2d4", "c5d4"): "f3d4",
    
    # Najdorf Variation
    ("e2e4", "c7c5", "g1f3", "d7d6", "d2d4", "c5d4", "f3d4"): "g8f6",
    ("e2e4", "c7c5", "g1f3", "d7d6", "d2d4", "c5d4", "f3d4", "g8f6"): "b1c3",
    ("e2e4", "c7c5", "g1f3", "d7d6", "d2d4", "c5d4", "f3d4", "g8f6", "b1c3"): "a7a6",

    # ==========================================
    #        FRENCH DEFENSE (1. e4 e6)
    # ==========================================
    ("e2e4", "e7e6"): "d2d4",
    ("e2e4", "e7e6", "d2d4"): "d7d5",
    ("e2e4", "e7e6", "d2d4", "d7d5"): "b1c3", # Main line
    ("e2e4", "e7e6", "d2d4", "d7d5", "b1c3"): "g8f6",

    # ==========================================
    #        CARO-KANN (1. e4 c6)
    # ==========================================
    ("e2e4", "c7c6"): "d2d4",
    ("e2e4", "c7c6", "d2d4"): "d7d5",
    ("e2e4", "c7c6", "d2d4", "d7d5"): "b1c3", # Classical Variation
    ("e2e4", "c7c6", "d2d4", "d7d5", "b1c3"): "d5e4",
    ("e2e4", "c7c6", "d2d4", "d7d5", "b1c3", "d5e4"): "c3e4",

    # ==========================================
    #        QUEEN'S GAMBIT (1. d4)
    # ==========================================
    ("d2d4",): "d7d5",
    ("d2d4", "d7d5"): "c2c4", # The Gambit
    
    # Queen's Gambit Declined (e6)
    ("d2d4", "d7d5", "c2c4"): "e7e6",
    ("d2d4", "d7d5", "c2c4", "e7e6"): "b1c3",
    ("d2d4", "d7d5", "c2c4", "e7e6", "b1c3"): "g8f6",
    
    # Slav Defense (c6)
    # ("d2d4", "d7d5", "c2c4"): "c7c6",

    # ==========================================
    #        INDIAN DEFENSES (1. d4 Nf6)
    # ==========================================
    ("d2d4", "g8f6"): "c2c4",
    
    # King's Indian Defense (g6)
    ("d2d4", "g8f6", "c2c4"): "g7g6",
    ("d2d4", "g8f6", "c2c4", "g7g6"): "b1c3",
    ("d2d4", "g8f6", "c2c4", "g7g6", "b1c3"): "f8g7",
    ("d2d4", "g8f6", "c2c4", "g7g6", "b1c3", "f8g7"): "e2e4", # White grabs center
    
    # Nimzo-Indian Defense (e6)
    # ("d2d4", "g8f6", "c2c4"): "e7e6",
    # ("d2d4", "g8f6", "c2c4", "e7e6"): "b1c3",
    # ("d2d4", "g8f6", "c2c4", "e7e6", "b1c3"): "f8b4", # Pinning the knight
}

def get_book_move(move_log):
    """
    Checks if the current game history exists in our book.
    Returns the move string (e.g., "e2e4") if found, or None.
    """
    history = []
    for move in move_log:
        history.append(move.get_chess_notation())
    
    history_tuple = tuple(history)
    
    if history_tuple in book:
        return book[history_tuple]
    else:
        return None