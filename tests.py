import unittest
from gamestate import GameState, Move
from constants import *

class TestChessEngine(unittest.TestCase):

    def setUp(self):
        """Runs before EVERY test. Gives us a fresh board."""
        self.game = GameState()
        self.game.board = [EMPTY] * 64 # Start with empty board for custom setups

    def test_initial_setup(self):
        """Test 1: Does the standard board set up correctly?"""
        self.game.initial_setup()
        # Check corners
        self.assertEqual(self.game.board[0], bR) # Top Left Black Rook
        self.assertEqual(self.game.board[63], wR) # Bottom Right White Rook
        # Check kings
        self.assertEqual(self.game.board[4], bK)
        self.assertEqual(self.game.board[60], wK)
        # Check pawns
        self.assertEqual(self.game.board[8], bP)
        self.assertEqual(self.game.board[48], wP)

    def test_knight_moves(self):
        """Test 2: Do Knights jump correctly?"""
        # Place Knight in middle
        idx = 36 # e4
        self.game.board[idx] = wN
        self.game.white_to_move = True
        
        moves = self.game.get_valid_moves()
        
        # A Knight in the middle has 8 jumps
        self.assertEqual(len(moves), 8)
        
        # Verify a specific move target (e4 -> f6 is +2 row, +1 col -> index 21)
        # Note: e4 is row 4. f6 is row 2. 
        # e4(36) -> -16 (2 rows up) + 1 (1 col right) = 21.
        targets = [m.end_sq for m in moves]
        self.assertIn(21, targets)

    def test_pawn_mechanics(self):
        """Test 3: Pawn single push, double push, and capture."""
        self.game.initial_setup()
        self.game.white_to_move = True
        
        # We focus on the e2 pawn (index 52)
        # It should be able to move to e3 (44) and e4 (36)
        moves = self.game.get_valid_moves()
        e2_moves = [m for m in moves if m.start_sq == 52]
        
        targets = [m.end_sq for m in e2_moves]
        self.assertIn(44, targets) # Single push
        self.assertIn(36, targets) # Double push
        
        # Now let's setup a capture scenario
        self.game.board = [EMPTY] * 64
        self.game.board[52] = wP # White e2
        self.game.board[43] = bP # Black d3 (Target for capture)
        self.game.white_to_move = True
        
        moves = self.game.get_valid_moves()
        capture_move = [m for m in moves if m.end_sq == 43]
        
        self.assertTrue(len(capture_move) > 0, "Pawn should capture diagonally")

    def test_en_passant(self):
        """Test 4: The Complex En Passant Logic (Move, Capture, Undo)."""
        # Setup: White Pawn on e5 (28), Black Pawn on d7 (11)
        self.game.board[28] = wP
        self.game.board[11] = bP
        
        # 1. Black moves d7 -> d5 (Double Push)
        # d5 is index 27.
        move_black = Move(11, 27, self.game.board)
        self.game.white_to_move = False # Set turn to Black
        self.game.make_move(move_black)
        
        # Check EP Target
        # Target should be d6 (Index 19)
        self.assertEqual(self.game.en_passant_target, 19, "EP Target wrong after double push")
        
        # 2. White captures En Passant (e5 -> d6)
        move_ep = Move(28, 19, self.game.board)
        # We must manually flag it because we aren't using get_valid_moves generator here
        # But wait! Our Move class auto-detects flags in __init__.
        self.assertTrue(move_ep.is_enpassant_move, "Move class failed to detect EP")
        
        self.game.make_move(move_ep)
        
        # 3. Verify Board State
        self.assertEqual(self.game.board[27], EMPTY, "Captured pawn not removed!")
        self.assertEqual(self.game.board[19], wP, "Attacking pawn not on destination!")
        
        # 4. Verify Undo
        self.game.undo_move()
        self.assertEqual(self.game.board[27], bP, "Undo failed: Captured pawn not returned")
        self.assertEqual(self.game.board[19], EMPTY, "Undo failed: Destination not cleared")
        self.assertEqual(self.game.en_passant_target, 19, "Undo failed: EP Target not restored")

    def test_castling_kingside(self):
        """Test 5: Castling Logic and Undo."""
        # Setup: White King e1, Rook h1. Empty path.
        self.game.board[60] = wK
        self.game.board[63] = wR
        self.game.white_to_move = True
        self.game.white_king_location = 60
        # Ensure rights are True
        self.game.current_castling_rights.wks = True
        
        # 1. Generate moves
        moves = self.game.get_valid_moves()
        castle_move = [m for m in moves if m.is_castle_move and m.end_sq == 62]
        
        self.assertTrue(len(castle_move) > 0, "Kingside castle not generated")
        
        # 2. Execute
        self.game.make_move(castle_move[0])
        
        # King should be on g1(62), Rook on f1(61)
        self.assertEqual(self.game.board[62], wK)
        self.assertEqual(self.game.board[61], wR)
        self.assertEqual(self.game.board[63], EMPTY) # Old rook square empty
        
        # 3. Undo
        self.game.undo_move()
        self.assertEqual(self.game.board[60], wK)
        self.assertEqual(self.game.board[63], wR)
        self.assertEqual(self.game.board[61], EMPTY)
        self.assertTrue(self.game.current_castling_rights.wks, "Rights not restored")

    def test_pin_logic(self):
        """Test 6: Absolute Pin (Piece cannot move if it exposes King)."""
        # White King e1(60), White Rook e2(52), Black Rook e8(4)
        self.game.board[60] = wK
        self.game.white_king_location = 60
        self.game.board[52] = wR # The pinned piece
        self.game.board[4] = bR  # The attacker
        
        self.game.white_to_move = True
        
        moves = self.game.get_valid_moves()
        
        # Find moves starting from e2
        rook_moves = [m for m in moves if m.start_sq == 52]
        
        # The rook can ONLY move vertically (staying on file e).
        # It CANNOT move horizontally (e.g., e2 -> d2).
        for move in rook_moves:
            col_diff = abs( (move.end_sq % 8) - (move.start_sq % 8) )
            self.assertEqual(col_diff, 0, f"Pinned Rook moved horizontally! {move.get_chess_notation()}")
            
if __name__ == '__main__':
    unittest.main()