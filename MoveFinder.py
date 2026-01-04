import random
import time
from evaluation import evaluate_board
from constants import *
import opening_book
from transposition import transposition_table, EXACT, ALPHA, BETA
from zobrist import PIECE_TO_ZOBRIST
# Constants
CHECKMATE = 100000
STALEMATE = 0
DEPTH = 7 # Base depth setting
TIME_LIMIT_SECONDS = 10

# Values for Move Ordering (Multiplied by 10 for better granularity)
# We prioritize capturing high-value pieces.
piece_values_order = {
    wP: 10, wN: 30, wB: 30, wR: 50, wQ: 90, wK: 1000, # White Pieces
    bP: 10, bN: 30, bB: 30, bR: 50, bQ: 90, bK: 1000, # Black Pieces
    EMPTY: 0
}

# Killer heuristic: remember best non-capturing moves at each depth
# Each entry is [killer_move_1, killer_move_2]
KILLER_MOVES = [[None, None] for _ in range(20)]  # Support up to depth 20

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
    
    # Clear killer moves cache between searches to prevent pollution
    global KILLER_MOVES
    KILLER_MOVES = [[None, None] for _ in range(20)]

    search_start = time.perf_counter()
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
    elif piece_count <= 12:
        current_depth = DEPTH-1
    else:
        current_depth = DEPTH-2
    
    # Sort moves by score first
    valid_moves.sort(key=score_move, reverse=True)
    
    # Then shuffle moves with equal scores to add randomness
    # Group moves by score and shuffle within each group
    i = 0
    while i < len(valid_moves):
        j = i
        current_score = score_move(valid_moves[i])
        while j < len(valid_moves) and score_move(valid_moves[j]) == current_score:
            j += 1
        # Shuffle the slice [i:j] if there are multiple moves with same score
        if j - i > 1:
            random.shuffle(valid_moves[i:j])
        i = j
    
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

    # Suppress verbose depth logging

    # ROOT LEVEL SEARCH
    for move in valid_moves:
        gamestate.make_move(move)
        
        # Get the opponent's moves for the next level
        next_moves = gamestate.get_valid_moves()
        
        # Call the worker!
        # We also FLIP the turn boolean (not gamestate.white_to_move)
        score = find_move_alpha_beta(
            gamestate,
            next_moves,
            current_depth,
            alpha,
            beta,
            not gamestate.white_to_move,
            search_start,
            TIME_LIMIT_SECONDS,
        )
        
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

def find_move_alpha_beta(gamestate, valid_moves, depth, alpha, beta, white_to_move, start_time, time_limit):
    """
    THE WORKER.
    This function just calculates the score of a branch.
    It does NOT pick a move. It only returns a number (int).
    """
    
    # Time check to keep search within budget
    if time.perf_counter() - start_time >= time_limit:
        return evaluate_board(gamestate.board)

    # Check transposition table first
    key = gamestate.zobrist_key
    tt_entry = transposition_table.lookup(key)
    
    if tt_entry is not None and tt_entry.depth >= depth:
        if tt_entry.flag == EXACT:
            return tt_entry.score
        elif tt_entry.flag == ALPHA and tt_entry.score <= alpha:
            return alpha
        elif tt_entry.flag == BETA and tt_entry.score >= beta:
            return beta
    
    # 1. Base Case: Max depth reached or Game Over
    if depth == 0:
        return find_move_quiescence(gamestate, alpha, beta, white_to_move, start_time, time_limit)
    
    # Get best move from TT for move ordering
    tt_move = tt_entry.best_move if tt_entry is not None else None
    
    # Get killer moves for this depth
    depth_index = min(depth, len(KILLER_MOVES) - 1)
    killer1, killer2 = KILLER_MOVES[depth_index]
    
    valid_moves.sort(key=lambda m: score_move_with_heuristics(m, tt_move, killer1, killer2), reverse=True)
    
    best_move = None
    move_count = 0
    
    # 2. Maximizing Player (White)
    if white_to_move:
        max_score = -CHECKMATE
        
        for move in valid_moves:
            gamestate.make_move(move)
            next_moves = gamestate.get_valid_moves()
            
            # Recursion
            score = find_move_alpha_beta(gamestate, next_moves, depth - 1, alpha, beta, False, start_time, time_limit)
            
            gamestate.undo_move()
            
            max_score = max(max_score, score)
            
            # Pruning
            alpha = max(alpha, max_score)
            if beta <= alpha:
                # Store killer move if it's a non-capture
                if move.piece_captured == EMPTY and move_count < 2:
                    KILLER_MOVES[depth_index][move_count] = move
                    move_count += 1
                break
                
            # Track best move for TT
            if max_score > alpha:
                best_move = move
                
        # Store in transposition table
        flag = EXACT
        if max_score <= alpha:
            flag = ALPHA
        elif max_score >= beta:
            flag = BETA
            
        transposition_table.store(key, depth, max_score, flag, best_move)
        return max_score

    # 3. Minimizing Player (Black)
    else:
        min_score = CHECKMATE
        
        for move in valid_moves:
            gamestate.make_move(move)
            next_moves = gamestate.get_valid_moves()
            
            # Recursion
            score = find_move_alpha_beta(gamestate, next_moves, depth - 1, alpha, beta, True, start_time, time_limit)
            
            gamestate.undo_move()
            
            min_score = min(min_score, score)
            
            # Pruning
            beta = min(beta, min_score)
            if beta <= alpha:
                # Store killer move if it's a non-capture
                if move.piece_captured == EMPTY and move_count < 2:
                    KILLER_MOVES[depth_index][move_count] = move
                    move_count += 1
                break
                
            # Track best move for TT
            if min_score < beta:
                best_move = move
                
        # Store in transposition table
        flag = EXACT
        if min_score <= alpha:
            flag = ALPHA
        elif min_score >= beta:
            flag = BETA
            
        transposition_table.store(key, depth, min_score, flag, best_move)
        return min_score
    
def find_move_quiescence(gamestate, alpha, beta, white_to_move, start_time, time_limit):
    """
    The 'Quiet' Search.
    Only evaluates CAPTURES to prevent the 'Horizon Effect'.
    """
    
    # Time check to keep search within budget
    if time.perf_counter() - start_time >= time_limit:
        return evaluate_board(gamestate.board)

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
        score = find_move_quiescence(gamestate, alpha, beta, not white_to_move, start_time, time_limit)
        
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

# Helper function for move ordering with transposition table
def score_move_with_tt(move, tt_move):
    """Score moves, with TT move getting highest priority"""
    if tt_move is not None and move.move_id == tt_move.move_id:
        return 100000  # Highest priority for TT move
    return score_move(move)

def score_move_with_heuristics(move, tt_move, killer1, killer2):
    """Score moves with multiple heuristics: TT, killer moves, captures, promotions"""
    # Transposition table move gets highest priority
    if tt_move is not None and move.move_id == tt_move.move_id:
        return 200000
    
    # Killer moves (stored from previous alpha-beta cuts)
    if killer1 is not None and move.move_id == killer1.move_id:
        return 100000
    if killer2 is not None and move.move_id == killer2.move_id:
        return 95000
    
    # Standard scoring for captures and promotions
    return score_move(move)
