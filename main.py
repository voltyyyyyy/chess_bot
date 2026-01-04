from gamestate import GameState, Move
from constants import *
import MoveFinder
import opening_book

def main():
    game = GameState()
    game_over = False
    
    print("---------------------------------------")
    print("      CHESS ENGINE - CONSOLE MODE      ")
    print("---------------------------------------")
    print("Instructions:")
    print(" - Type moves as 'start' and 'end' coordinates (e.g., e2e4)")
    print(" - Type 'quit' to exit")
    print(" - You are playing as WHITE.")
    print("---------------------------------------")

    while not game_over:
        # 1. Calculate valid moves for the current turn
        valid_moves = game.get_valid_moves()
        
        # Check for Game Over (Checkmate or Stalemate)
        if len(valid_moves) == 0:
            print_game_over(game)
            game_over = True
            break

        # 2. Print the board
        game.print_board()

        # 3. WHITE'S TURN (Human)
        if game.white_to_move:
            user_input = input("\nEnter your move (e.g., e2e4): ").strip().lower()
            
            if user_input == "quit":
                break
                
            # Attempt to process the move
            if len(user_input) == 4:
                # Convert "e2" -> index 52
                start_sq = parse_square(user_input[0:2])
                end_sq = parse_square(user_input[2:4])
                
                if start_sq is not None and end_sq is not None:
                    # Create a temporary move object to check against valid_moves
                    wanted_move = Move(start_sq, end_sq, game.board)
                    
                    # Check if this move is in the list of valid moves
                    found = False
                    for move in valid_moves:
                        if move == wanted_move:
                            game.make_move(move)
                            found = True
                            print(f"You played: {user_input}")
                            break
                    
                    if not found:
                        print("Illegal move! Try again.")
                else:
                    print("Invalid coordinates. Use format 'e2e4'.")
            else:
                print("Invalid format. Use 4 characters like 'e2e4'.")

        # 4. BLACK'S TURN (AI)
        else:
            # Check for book move FIRST, before any search
            book_move_notation = opening_book.get_book_move(game.move_log)
            if book_move_notation is not None:
                print(f"\nBook Move Found! Playing instantly: {book_move_notation}")
                # Find the move object that matches the book move notation
                for move in valid_moves:
                    if move.get_chess_notation() == book_move_notation:
                        game.make_move(move)
                        print(f"AI played: {move.get_chess_notation()}")
                        ai_move = move
                        break
                else:
                    # If book move not found in valid moves, fallback to normal search
                    print("\nAI is thinking...")
                    ai_move = MoveFinder.find_best_move(game, valid_moves)
                    
                    if ai_move is None:
                        print("AI has no moves!")
                        game_over = True
                    else:
                        game.make_move(ai_move)
                        print(f"AI played: {ai_move.get_chess_notation()}")
            else:
                # No book move - do normal search
                print("\nAI is thinking...")
                ai_move = MoveFinder.find_best_move(game, valid_moves)
                
                if ai_move is None:
                    print("AI has no moves!")
                    game_over = True
                else:
                    game.make_move(ai_move)
                    print(f"AI played: {ai_move.get_chess_notation()}")

def parse_square(sq_str):
    """
    Converts 'e2' to 52.
    Returns None if invalid.
    """
    cols = {"a": 0, "b": 1, "c": 2, "d": 3, "e": 4, "f": 5, "g": 6, "h": 7}
    rows = {"8": 0, "7": 1, "6": 2, "5": 3, "4": 4, "3": 5, "2": 6, "1": 7}
    
    if sq_str[0] in cols and sq_str[1] in rows:
        col = cols[sq_str[0]]
        row = rows[sq_str[1]]
        return row * 8 + col
    return None

def print_game_over(game):
    if game.in_check():
        winner = "Black" if game.white_to_move else "White"
        print(f"\nCHECKMATE! {winner} wins!")
    else:
        print("\nSTALEMATE! It's a draw.")

if __name__ == "__main__":
    main()
