import random
from evaluation import evaluate_board
from constants import *
import opening_book
# Constants
CHECKMATE = 100000
STALEMATE = 0
DEPTH = 7 # Change this to 4 if you want it to be stronger (but slower)

# Values for Move Ordering (Multiplied by 10 for better granularity)
# We prioritize capturing high-value pieces.
piece_values_order = {
    wP: 10, wN: 30, wB: 30, wR: 50, wQ: 90, wK: 1000, # White Pieces
    bP: 10, bN: 30, bB: 30, bR: 50, bQ: 90, bK: 1000, # Black Pieces
    EMPTY: 0
}

def score_move(move):
    """
    Heuristic to order moves.
    Highest scoring moves are checked first.
    """
    
    # 1. Capture Move Logic (MVV-LVA)
    if move.piece_captured != EMPTY:
        # Score = 10 * Victim - Aggressor
        # Example: Pawn (10) takes Queen (90) -> 900 - 10 = 890 (High Priority)
        # Example: Queen (90) takes Pawn (10) -> 100 - 90 = 10 (Low Priority)
        
        victim_value = piece_values_order[abs(move.piece_captured)]
        aggressor_value = piece_values_order[abs(move.piece_moved)]
        
        return 10 * victim_value - aggressor_value

    # 2. Promotion Logic
    if move.is_pawn_promotion:
        return 900 # Highly desirable!

    # 3. Quiet Moves (Non-captures)
    return 0

def find_best_move(gamestate, valid_moves):
    """
    THE MANAGER.
    This function handles the 'Root Node' of the tree.
    It loops through the first layer of moves and picks the best one.
    """
    global next_move 
    next_move = None
    # 1. Check for opening book move
    book_move = opening_book.get_book_move(gamestate.move_log)
    if book_move is not None:
        print("Book Move Found!")
        for move in valid_moves:
            if move.get_chess_notation() == book_move:
                return move
    piece_count = 0
    for square in gamestate.board:
        if square != 0:
            piece_count += 1

    if piece_count <= 6:
        current_depth = DEPTH
        print(f"Endgame detected ({piece_count} pieces). Searching Depth 5...")
    elif piece_count <= 12:
        current_depth = DEPTH-1
        print(f"Late Game detected ({piece_count} pieces). Searching Depth 4...")
    else:
        current_depth = DEPTH-2
        print(f"Middlegame ({piece_count} pieces). Searching Depth 3...")
    
    # Shuffle to ensure random gameplay if scores are tied
    valid_moves.sort(key=score_move, reverse=True)
    
    # Setup initial Alpha-Beta values
    # Alpha: Best option for White (Maximize)
    # Beta: Best option for Black (Minimize)
    alpha = -CHECKMATE
    beta = CHECKMATE
    
    # Initialize "Best Score" depending on who is playing
    if gamestate.white_to_move:
        best_score = -CHECKMATE
    else:
        best_score = CHECKMATE
        
    best_move = None

    print(f"AI Thinking at Depth {current_depth}...")

    # ROOT LEVEL SEARCH
    for move in valid_moves:
        gamestate.make_move(move)
        
        # Get the opponent's moves for the next level
        next_moves = gamestate.get_valid_moves()
        
        # Call the worker!
        # We also FLIP the turn boolean (not gamestate.white_to_move)
        score = find_move_alpha_beta(gamestate, next_moves, current_depth, alpha, beta, not gamestate.white_to_move)
        
        gamestate.undo_move()
        
        # Logic for WHITE (Maximizing)
        if gamestate.white_to_move:
            if score > best_score:
                best_score = score
                best_move = move
            # Update Alpha (White's floor)
            alpha = max(alpha, best_score)
            
        # Logic for BLACK (Minimizing)
        else:
            if score < best_score:
                best_score = score
                best_move = move
            # Update Beta (Black's ceiling)
            beta = min(beta, best_score)
            
    return best_move

def find_move_alpha_beta(gamestate, valid_moves, depth, alpha, beta, white_to_move):
    """
    THE WORKER.
    This function just calculates the score of a branch.
    It does NOT pick a move. It only returns a number (int).
    """
    
    # 1. Base Case: Max depth reached or Game Over
    if depth == 0:
        return find_move_quiescence(gamestate, alpha, beta, white_to_move)
    
    valid_moves.sort(key=score_move, reverse=True)
    # 2. Maximizing Player (White)
    if white_to_move:
        max_score = -CHECKMATE
        
        for move in valid_moves:
            gamestate.make_move(move)
            next_moves = gamestate.get_valid_moves()
            
            # Recursion
            score = find_move_alpha_beta(gamestate, next_moves, depth - 1, alpha, beta, False)
            
            gamestate.undo_move()
            
            max_score = max(max_score, score)
            
            # Pruning
            alpha = max(alpha, max_score)
            if beta <= alpha:
                break
                
        return max_score

    # 3. Minimizing Player (Black)
    else:
        min_score = CHECKMATE
        
        for move in valid_moves:
            gamestate.make_move(move)
            next_moves = gamestate.get_valid_moves()
            
            # Recursion
            score = find_move_alpha_beta(gamestate, next_moves, depth - 1, alpha, beta, True)
            
            gamestate.undo_move()
            
            min_score = min(min_score, score)
            
            # Pruning
            beta = min(beta, min_score)
            if beta <= alpha:
                break
                
        return min_score
    
def find_move_quiescence(gamestate, alpha, beta, white_to_move):
    """
    The 'Quiet' Search.
    Only evaluates CAPTURES to prevent the 'Horizon Effect'.
    """
    
    # 1. Stand Pat
    # If we do nothing, what is the score?
    stand_pat = evaluate_board(gamestate.board)
    
    # 2. Pruning (Beta Cutoff)
    # If the current position is already too good, the opponent won't let us get here.
    if white_to_move:
        if stand_pat >= beta:
            return beta
        if stand_pat > alpha:
            alpha = stand_pat
    else:
        if stand_pat <= alpha:
            return alpha
        if stand_pat < beta:
            beta = stand_pat

    # 3. Generate ONLY Captures
    # We pass a flag to get_valid_moves to only return attacks
    # (We need to update gamestate.py to support this flag!)
    valid_moves = gamestate.get_valid_moves(only_captures=True)
    
    # Sort captures (MVV-LVA) - Crucial for speed!
    valid_moves.sort(key=score_move, reverse=True)

    # 4. Search Loop
    for move in valid_moves:
        gamestate.make_move(move)
        
        # Recursion: Keep searching until quiet
        # Note: We do NOT decrease depth here. We go until exhaustion.
        score = find_move_quiescence(gamestate, alpha, beta, not white_to_move)
        
        gamestate.undo_move()

        if white_to_move:
            if score >= beta:
                return beta
            if score > alpha:
                alpha = score
        else:
            if score <= alpha:
                return alpha
            if score < beta:
                beta = score
                
    return alpha if white_to_move else beta