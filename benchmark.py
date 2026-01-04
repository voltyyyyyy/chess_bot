"""
Benchmark script to test chess engine optimizations
"""
import time
from gamestate import GameState
from MoveFinder import find_best_move, transposition_table

def run_benchmark():
    """Run a simple benchmark to test the optimizations"""
    print("=" * 50)
    print("CHESS ENGINE OPTIMIZATION BENCHMARK")
    print("=" * 50)
    
    # Test position 1: Starting position
    print("\nTest 1: Starting Position")
    game = GameState()
    valid_moves = game.get_valid_moves()
    
    print(f"Number of legal moves: {len(valid_moves)}")
    
    start_time = time.time()
    transposition_table.clear()
    move = find_best_move(game, valid_moves)
    end_time = time.time()
    
    print(f"Time taken: {end_time - start_time:.2f} seconds")
    print(f"TT stats: {transposition_table.get_stats()}")
    if move:
        print(f"Best move: {move.get_chess_notation()}")
    
    # Test position 2: Midgame position
    print("\nTest 2: Midgame Position")
    game = GameState()
    # Setup a typical midgame position
    # Clear board for custom position
    game.board = [0] * 64
    game.board[0] = -4  # Black rook on a8
    game.board[1] = -3  # Black bishop on b8
    game.board[2] = 0   # Empty
    game.board[3] = -5  # Black queen on d8
    game.board[4] = -6  # Black king on e8
    game.board[5] = -3  # Black bishop on f8
    game.board[6] = -2  # Black knight on g8
    game.board[7] = -4  # Black rook on h8
    
    for i in range(8):  # Black pawns
        game.board[8 + i] = -1
    game.board[27] = 1  # White pawn on e4
    game.board[28] = 3  # White bishop on f4
    game.board[35] = 2  # White knight on d3
    game.board[36] = 5  # White queen on e3
    game.board[39] = 6  # White king on h3
    
    for i in range(5):  # Some white pawns
        game.board[48 + i] = 1
        
    game.white_king_location = 39
    game.black_king_location = 4
    game.white_to_move = True
    game._update_zobrist_hash()
    
    valid_moves = game.get_valid_moves()
    print(f"Number of legal moves: {len(valid_moves)}")
    
    start_time = time.time()
    transposition_table.clear()
    move = find_best_move(game, valid_moves)
    end_time = time.time()
    
    print(f"Time taken: {end_time - start_time:.2f} seconds")
    print(f"TT stats: {transposition_table.get_stats()}")
    if move:
        print(f"Best move: {move.get_chess_notation()}")
    
    print("\n" + "=" * 50)
    print("BENCHMARK COMPLETE")
    print("=" * 50)

if __name__ == "__main__":
    run_benchmark()
