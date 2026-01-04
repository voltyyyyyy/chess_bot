from constants import *
from zobrist import compute_zobrist_key, PIECE_TO_ZOBRIST, ZobristPiece, ZobristWhiteToMove, ZobristEnPassant, ZobristCastling


class CastlingRights:
    def __init__(self, wks, wqs, bks, bqs):
        self.wks = wks # White King Side
        self.wqs = wqs # White Queen Side
        self.bks = bks # Black King Side
        self.bqs = bqs # Black Queen Side

"""
The GameState class holds the current state of the game
It is represented using a 1D list of size 64
0 is the top left corner
63 is the bottom right corner
"""
class GameState:
    def __init__(self):
        self.board=[EMPTY]*64 # empty means 0, imported from constants library
        self.white_to_move=True # boolean value
        self.move_log=[] # stack to keep track of moves for undoing later
        self.en_passant_target=None
        self.en_passant_log=[self.en_passant_target]
        #explicit varaibles to keep track of king
        self.white_king_location=60
        self.black_king_location=4
        self.current_castling_rights=CastlingRights(True, True, True, True)
        #need a log for castling rights, because undoing a move needs to restore the castling rights
        self.castle_rights_log=[CastlingRights(True, True, True, True)]
        
        # Zobrist hash for the current position
        self.zobrist_key = None
        self.initial_setup() # call intial setup function
        self.zobrist_key = compute_zobrist_key(self.board, self.white_to_move, 
                                               self.en_passant_target, self.current_castling_rights)

    def initial_setup(self):
        #place pawns
        for col in range(8):
            self.board[8+col]=bP
            self.board[48+col]=wP
        #place major pieces
        back_rank=[wR,wN,wB,wQ,wK,wB,wN,wR]
        for col in range(8):
            self.board[56+col]=back_rank[col]
            self.board[0+col]=back_rank[col]*-1 # black back rank, just multiply by -1
    
    def print_board(self):
        """Prints the board to the console so we can see it."""
        print("  a b c d e f g h")
        print(" +-----------------+")
        
        for row in range(8):
            # Print the rank number on the left (8 down to 1)
            rank_label = 8 - row
            print(f"{rank_label}|", end="")
            
            for col in range(8):
                # Convert (row, col) to our list index (0-63)
                index = row * 8 + col
                piece = self.board[index]
                
                # Get the symbol from our constants dictionary
                symbol = PIECE_SYMBOLS[piece]
                print(symbol, end=" ")
            
            print(f"|{rank_label}") # Print rank number on the right
            
        print(" +-----------------+")
        print("  a b c d e f g h")
        print(f"Turn: {'White' if self.white_to_move else 'Black'}")

    def make_move(self, move):
        # executes a move on the board
        # takes in a Move object, updates board position
        self.board[move.start_sq]=EMPTY
        self.board[move.end_sq]=move.piece_moved
        # update Turn
        self.white_to_move=not self.white_to_move
        # log the move
        self.move_log.append(move)
        self.en_passant_log.append(self.en_passant_target)
        # king moves
        if move.piece_moved == wK:
            self.white_king_location = move.end_sq
        elif move.piece_moved == bK:
            self.black_king_location = move.end_sq

        piece_type=abs(move.piece_moved)

        #en passant capture logic
        #remember, we abs the piece type, so only need to check for wP 
        if piece_type==wP and move.end_sq==self.en_passant_target:
            if not self.white_to_move:
                self.board[move.end_sq+8]=EMPTY
            else:
                self.board[move.end_sq-8]=EMPTY

        # if it is a pawn and has moved 2 squares, set the target square behind it
        if piece_type==wP and abs(move.start_sq-move.end_sq)==16:
            self.en_passant_target=(move.start_sq+move.end_sq)//2 # target square is the square behind the ending square
            #print(f"DEBUG: Set EP Target to {self.en_passant_target}")
        else:
            self.en_passant_target=None
        #pawn promotion behaviour, if white reaches row 0 or black reaches row 7, auto queen
        row=move.end_sq//8
        if piece_type==wP:
            if row==0:
                self.board[move.end_sq]=wQ
            elif row==7:
                self.board[move.end_sq]=bQ

        #castling logic
        if move.is_castle_move:
            # King Side Castle (End > Start, e.g., 62 > 60)
            if move.end_sq - move.start_sq == 2: 
                # Move Rook from H-file to F-file
                rook_start = move.end_sq + 1 # e.g. 63 (h1)
                rook_end = move.end_sq - 1   # e.g. 61 (f1)
                
                self.board[rook_end] = self.board[rook_start] # Move Rook
                self.board[rook_start] = EMPTY               # Erase old Rook
                
            # Queen Side Castle (End < Start, e.g., 58 < 60)
            else: 
                # Move Rook from A-file to D-file
                rook_start = move.end_sq - 2 # e.g. 56 (a1)
                rook_end = move.end_sq + 1   # e.g. 59 (d1)
                
                self.board[rook_end] = self.board[rook_start]
                self.board[rook_start] = EMPTY
        self.update_castle_rights(move)
        new_rights = CastlingRights(
            self.current_castling_rights.wks,
            self.current_castling_rights.wqs,
            self.current_castling_rights.bks,
            self.current_castling_rights.bqs
        )
        self.castle_rights_log.append(new_rights)
        
        # Update Zobrist hash incrementally after all board changes
        self._update_zobrist_hash()
    
    def _update_zobrist_hash(self):
        """Update Zobrist hash from current position (recompute)"""
        self.zobrist_key = compute_zobrist_key(self.board, self.white_to_move, 
                                               self.en_passant_target, self.current_castling_rights)
    
    def _incremental_hash_update_before_move(self, move):
        """
        Helper to update Zobrist hash incrementally before making a move
        For internal use - handles piece movements
        """
        # Note: This is complex to get right, so we just recompute
        # In a production engine, you'd handle each case incrementally
        pass
    
    def undo_move(self):
        """
        Reverts the last move.
        Handles: Piece placement, Turn switch, Castling rights, En Passant, Promotions.
        """
        if len(self.move_log) == 0:
            return

        # 1. Pop the last move
        move = self.move_log.pop()
        
        # 2. Standard Revert
        # Put the moved piece back on the start square
        self.board[move.start_sq] = move.piece_moved 
        # Put the captured piece (or empty) back on the end square
        self.board[move.end_sq] = move.piece_captured
        
        # Switch turn back
        self.white_to_move = not self.white_to_move
        
        # 3. Restore King Location
        # We must track the King to calculate valid moves efficiently
        if move.piece_moved == wK:
            self.white_king_location = move.start_sq
        elif move.piece_moved == bK:
            self.black_king_location = move.start_sq

        # 4. SPECIAL: En Passant Undo
        # The standard revert above put the 'captured' piece (Empty) on the end square.
        # But for En Passant, the captured pawn wasn't on the end square—it was behind it.
        if move.is_enpassant_move:
            # Clean up the destination square (it should be empty)
            self.board[move.end_sq] = EMPTY 
            
            # Put the enemy pawn back on the correct square
            # If we just undid White's move (so it is now White's turn again),
            # we need to restore the Black pawn that was captured.
            if self.white_to_move: 
                self.board[move.end_sq + 8] = bP
            else:
                self.board[move.end_sq - 8] = wP
        
        # 5. SPECIAL: Restore Castling
        # The standard revert put the King back, but the Rook is still in the middle.
        # We must push the Rook back to its corner.
        if move.is_castle_move:
            # King Side Castle (move diff is +2)
            if move.end_sq - move.start_sq == 2:
                rook_current = move.end_sq - 1   # f1/f8
                rook_corner = move.end_sq + 1    # h1/h8
                
                self.board[rook_corner] = self.board[rook_current] # Move Rook to corner
                self.board[rook_current] = EMPTY                   # Clear middle square
                
            # Queen Side Castle (move diff is -2)
            else:
                rook_current = move.end_sq + 1   # d1/d8
                rook_corner = move.end_sq - 2    # a1/a8
                
                self.board[rook_corner] = self.board[rook_current]
                self.board[rook_current] = EMPTY

        # 6. SPECIAL: Restore En Passant Target
        # We remove the target created by the move we just undid...
        self.en_passant_target = self.en_passant_log.pop()

        # 7. SPECIAL: Restore Castling Rights
        # Remove the rights from the move we just undid...
        self.castle_rights_log.pop()
        # ...and copy the previous rights back into the active object.
        rights = self.castle_rights_log[-1] 
        self.current_castling_rights.wks = rights.wks
        self.current_castling_rights.wqs = rights.wqs
        self.current_castling_rights.bks = rights.bks
        self.current_castling_rights.bqs = rights.bqs
        
        # Update Zobrist hash after undo
        self._update_zobrist_hash()

    def get_all_possible_moves(self, include_castling=True):
        """
        Docstring for get_all_possible_moves
        """
        moves=[]
        for r in range(8):
            for c in range(8):
                turn=self.board[r*8+c]# get the piece number
                # check if the current piece belongs to the player or computer
                # only generate moves for the player/ computer
                if (self.white_to_move and turn > 0) or (not self.white_to_move and turn < 0):
                    piece_type=abs(turn) # get the piece type regardless of colour
                    if piece_type == wP: # Pawn (1)
                        self.get_pawn_moves(r, c, moves)
                    elif piece_type == wR: # Rook (4)
                        self.get_rook_moves(r, c, moves)
                    elif piece_type == wB: # Bishop (3)
                        self.get_bishop_moves(r, c, moves)
                    elif piece_type == wQ: # Queen (5)
                        self.get_queen_moves(r, c, moves)
                    elif piece_type == wK: # King (6)
                        self.get_king_moves(r, c, moves, include_castling)
                    elif piece_type == wN: # Knight (2)
                        self.get_knight_moves(r, c, moves)
        return moves

    def get_sliding_moves(self, r, c, moves, directions):
        """
        Docstring for get_sliding_moves
        
        :param self: Description
        :param r: starting row
        :param c: starting  column
        :param moves: list to append valid moves to
        :param directions: list of (row_change, col_change) tuples
        Directions are (row_change, column_change)
        North:(-1,0)
        South:(1,0)
        East: (0,1)
        West:(-1,0)
        """
        start_index=r*8+c
        if self.white_to_move:
            enemy_color_check=-1
        else:
            enemy_color_check=1
        for d in directions:
            for i in range(1,8): # max distance is 7 squares
                end_row=r+d[0]*i # index 0 of direction NSEW or so on
                end_col=c+d[1]*i
                # check if OFF board
                if 0<=end_row<8 and 0<=end_col<8:
                    # calculate the end index of the piece
                    end_index=end_row*8 +end_col
                    end_piece=self.board[end_index] # checks the piece at the target index
                    if end_piece==EMPTY:
                        #valid move, keep sliding
                        moves.append(Move(start_index, end_index, self.board)) # calls the move class, creates a new move object
                    
                    #this checks if the piece at the destination is an enmy piece that can be catured
                    #end_piece>0 means its a white piece, can be captured if not white's turn
                    #end_piece<0 means its a black piece, can be captured it it is white's turn
                    elif (end_piece>0 and not self.white_to_move) or (end_piece<0 and self.white_to_move):
                        moves.append(Move(start_index, end_index, self.board))
                        break
                    else:
                        # friendly pice
                        break
                else:
                    # off the board
                    break
    
    def get_rook_moves(self,r,c, moves):
        # up, down, left right
        directions=[(-1,0),(1,0),(0,-1),(0,1)]
        self.get_sliding_moves(r,c,moves, directions)
    
    def get_bishop_moves(self,r,c,moves):
        #diagonals
        directions=[(-1,-1),(1,1),(1,-1),(-1,1)]
        self.get_sliding_moves(r,c,moves, directions)

    def get_queen_moves(self, r, c, moves):
        # All 8 directions
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1), 
                      (-1, -1), (-1, 1), (1, -1), (1, 1)]
        self.get_sliding_moves(r, c, moves, directions)
    
    def get_pawn_moves(self, r, c, moves):
        # moves foward 1 or 2 
        # captures diagonally
        # can en passant
        if self.white_to_move:
            # 1 square move, no need for boundary checks, because of promotion
            if self.board[(r-1)*8+c]==EMPTY:
                moves.append(Move(r * 8 + c, (r - 1) * 8 + c, self.board))
                #2 square move
                # if back rank and 2 in front is
                if r==6 and self.board[(r-2)*8+c]==EMPTY:
                    moves.append(Move(r*8+c, (r-2)*8+c, self.board))
            #left diagonal captures
            if c-1>=0: # check boundary
                sq_index=(r-1)*8+(c-1)
                if self.board[sq_index] < 0: # Enemy (Black) piece
                    moves.append(Move(r * 8 + c, sq_index, self.board))
                elif sq_index == self.en_passant_target: # En Passant
                     moves.append(Move(r * 8 + c, sq_index, self.board))
            if c + 1 < 8: # Check board boundary
                sq_index = (r - 1) * 8 + (c + 1)
                if self.board[sq_index] < 0: # Enemy (Black) piece
                    moves.append(Move(r * 8 + c, sq_index, self.board))
                elif sq_index == self.en_passant_target: # En Passant
                     moves.append(Move(r * 8 + c, sq_index, self.board))
        else:
            #3 black pawn moves
            if self.board[(r+1)*8+c]==EMPTY:
                moves.append(Move(r * 8 + c, (r + 1) * 8 + c, self.board))
                #2 square move
                # if back rank and 2 in front is
                if r==6 and self.board[(r+2)*8+c]==EMPTY:
                    moves.append(Move(r*8+c, (r+2)*8+c, self.board))
            #left diagonal captures
            if c-1>=0: # check boundary
                sq_index=(r+1)*8+(c-1)
                if self.board[sq_index] > 0: # Enemy (white) piece
                    moves.append(Move(r * 8 + c, sq_index, self.board))
                elif sq_index == self.en_passant_target: # En Passant
                     moves.append(Move(r * 8 + c, sq_index, self.board))
            if c + 1 < 8: # Check board boundary
                sq_index = (r + 1) * 8 + (c + 1)
                if self.board[sq_index] > 0: # Enemy (white) piece
                    moves.append(Move(r * 8 + c, sq_index, self.board))
                elif sq_index == self.en_passant_target: # En Passant
                     moves.append(Move(r * 8 + c, sq_index, self.board))




    def get_knight_moves(self, r, c, moves):
        # All 8 "L" shapes
        start_index=r*8+c
        knight_moves = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),(1, -2), (1, 2), (2, -1), (2, 1)]
        #cannot use sliding moces, not sliding
        for m in knight_moves:
            end_row=r+m[0]
            end_col=c+m[1]
            #out of bounds check
            if 0<=end_row<8 and 0<=end_col<8:
                end_index=end_row*8 +end_col
                end_piece=self.board[end_index]
                # if empty or nott friendly piece, then its okay to move/ capture
                if (self.white_to_move and end_piece<=0) or (not self.white_to_move and end_piece>=0):
                    moves.append(Move(start_index, end_index, self.board))



    def get_king_moves(self, r, c, moves, include_castling):
        #not checking for checks yet
        king_moves = [(-1, 0), (1, 0), (0, -1), (0, 1), 
                      (-1, -1), (-1, 1), (1, -1), (1, 1)]
        if include_castling:
            self.get_castle_moves(r, c, moves)
        start_index=r*8+c
        for m in king_moves:
            end_row=r+m[0]
            end_col=c+m[1]
            if 0 <= end_row < 8 and 0 <= end_col < 8:
                end_index = end_row * 8 + end_col
                end_piece = self.board[end_index]
                if (self.white_to_move and end_piece<=0) or (not self.white_to_move and end_piece>=0):
                    moves.append(Move(start_index, end_index, self.board))
        
    def get_valid_moves(self):
        """
        takes in the full array of all possible moves and removes the ones that move the king into check 
    
        1) generate all possible moves
        2) filter out moves that leaves the king in check
        """
        moves=self.get_all_possible_moves() # returns an array of all possible moves
        #filter moves
        for i in range(len(moves)-1, -1, -1):
            move=moves[i]
            #make the move
            self.make_move(move)
            # switch the turn
            self.white_to_move=not self.white_to_move
            #check if the king is under attack
            if self.in_check():
                moves.remove(move) # remove the move from possible moves
            #switrch turn back and undo
            self.white_to_move= not self.white_to_move
            self.undo_move()
        return moves
    
    def in_check(self):
        """
        Determines if the current player is under attack
        """
        if self.white_to_move:
            return self.square_under_attack(self.white_king_location)
        else:
            return self.square_under_attack(self.black_king_location)
    
    def square_under_attack(self, square_index):
        """
        Checks if enemy can attack the square at square_index (0-63)
        """
        # 1. Switch to opponent's point of view
        self.white_to_move = not self.white_to_move
        
        # 2. Generate all of their possible moves
        opp_moves = self.get_all_possible_moves(include_castling=False)
        
        # 3. Switch turn back to original player
        self.white_to_move = not self.white_to_move
        
        # 4. Check if any of their moves land on our square
        for move in opp_moves:
            if move.end_sq == square_index:
                return True
        return False
    
    def update_castle_rights(self, move):
        """
        Updates castling rights if the King or Rook moves.
        Note: This does not handle the logic of *castling itself* (moving 2 pieces),
        it only handles the *permissions*.
        """
        piece = move.piece_moved
        
        # 1. If King moves, lose all rights for that color
        if piece == wK:
            self.current_castling_rights.wks = False
            self.current_castling_rights.wqs = False
        elif piece == bK:
            self.current_castling_rights.bks = False
            self.current_castling_rights.bqs = False
            
        # 2. If Rook moves, lose rights for that side
        elif piece == wR:
            if move.start_sq == 63: # h1 Rook
                self.current_castling_rights.wks = False
            elif move.start_sq == 56: # a1 Rook
                self.current_castling_rights.wqs = False
        elif piece == bR:
            if move.start_sq == 7: # h8 Rook
                self.current_castling_rights.bks = False
            elif move.start_sq == 0: # a8 Rook
                self.current_castling_rights.bqs = False
                
        # 3. If a Rook is CAPTURED, the opponent loses rights on that side
        # (e.g., if White captures Black's a8 Rook, Black can't castle Queen-side)
        if move.piece_captured == wR:
            if move.end_sq == 63: self.current_castling_rights.wks = False
            elif move.end_sq == 56: self.current_castling_rights.wqs = False
        elif move.piece_captured == bR:
            if move.end_sq == 7: self.current_castling_rights.bks = False
            elif move.end_sq == 0: self.current_castling_rights.bqs = False

    def get_castle_moves(self, r, c, moves):
        """
        Generate legal castling moves for the King at (r, c).
        """
        # 1. You cannot castle if you are currently in check
        if self.square_under_attack(r * 8 + c):
            return

        # 2. WHITE CASTLING
        if self.white_to_move:
            # King Side (e1 -> g1)
            if self.current_castling_rights.wks:
                # Check if f1(61) and g1(62) are Empty
                if self.board[61] == EMPTY and self.board[62] == EMPTY:
                    # Check if f1 and g1 are safe (not under attack)
                    if not self.square_under_attack(61) and not self.square_under_attack(62):
                        moves.append(Move(60, 62, self.board))

            # Queen Side (e1 -> c1)
            if self.current_castling_rights.wqs:
                # Check if d1(59), c1(58), b1(57) are Empty
                if self.board[59] == EMPTY and self.board[58] == EMPTY and self.board[57] == EMPTY:
                    # Check if d1 and c1 are safe
                    if not self.square_under_attack(59) and not self.square_under_attack(58):
                        moves.append(Move(60, 58, self.board))
        
        # 3. BLACK CASTLING
        else:
            # King Side (e8 -> g8)
            if self.current_castling_rights.bks:
                # Check f8(5) and g8(6)
                if self.board[5] == EMPTY and self.board[6] == EMPTY:
                    if not self.square_under_attack(5) and not self.square_under_attack(6):
                        moves.append(Move(4, 6, self.board))

            # Queen Side (e8 -> c8)
            if self.current_castling_rights.bqs:
                # Check d8(3), c8(2), b8(1)
                if self.board[3] == EMPTY and self.board[2] == EMPTY and self.board[1] == EMPTY:
                    if not self.square_under_attack(3) and not self.square_under_attack(2):
                        moves.append(Move(4, 2, self.board))
    # In GameState class
    def get_valid_moves(self, only_captures=False):
        """
        Modified to support filtering for Quiescence Search.
        """
        # 1. Get all raw moves
        # (Optimisation: You could pass only_captures down to get_all_possible_moves 
        # to save even more time, but filtering here is easier for now)
        moves = self.get_all_possible_moves(include_castling=not only_captures)
        
        # 2. Filter for Check / Validity
        for i in range(len(moves)-1, -1, -1):
            move = moves[i]
            
            # OPTIMIZATION: If we only want captures, remove non-captures immediately
            if only_captures and move.piece_captured == 0:
                moves.remove(move)
                continue
                
            self.make_move(move)
            self.white_to_move = not self.white_to_move
            if self.in_check():
                moves.remove(move)
            self.white_to_move = not self.white_to_move
            self.undo_move()
            
        return moves



class Move:
    """
    Docstring for Move
    Computer's POV: index 0-63
    Human view: a8 to h1
    we need to translate between these 2 views
    """
    #mapping dictionaries
    ranks_to_rows = {"1": 7, "2": 6, "3": 5, "4": 4,
                     "5": 3, "6": 2, "7": 1, "8": 0}
    rows_to_ranks = {v: k for k, v in ranks_to_rows.items()} # Reverse map
    
    files_to_cols = {"a": 0, "b": 1, "c": 2, "d": 3,
                     "e": 4, "f": 5, "g": 6, "h": 7}
    cols_to_files = {v: k for k, v in files_to_cols.items()} # Reverse map

    def __init__(self, start_sq, end_sq, board):
        # 1. Basic Movement Data
        self.start_sq = start_sq
        self.end_sq = end_sq
        self.piece_moved = board[start_sq]
        self.piece_captured = board[end_sq]
        
        # Unique ID for hashing and comparison
        self.move_id = self.start_sq * 1000 + self.end_sq

        # 2. Initialize Special Move Flags (False by default)
        self.is_pawn_promotion = False
        self.is_enpassant_move = False
        self.is_castle_move = False

        piece_type = abs(self.piece_moved)

        # 3. Detect Pawn Promotion
        # Logic: If a Pawn lands on the last rank (0 for White, 7 for Black)
        if piece_type == 1: # 1 is Pawn
            # White Pawn (Positive) reaches Row 0 (Indices 0-7)
            if self.piece_moved > 0 and self.end_sq < 8:
                self.is_pawn_promotion = True
            # Black Pawn (Negative) reaches Row 7 (Indices 56-63)
            elif self.piece_moved < 0 and self.end_sq > 55:
                self.is_pawn_promotion = True

        # 4. Detect En Passant
        # Logic: If a Pawn moves diagonally but the destination square is EMPTY, 
        # it must be an En Passant capture.
        if piece_type == 1 and self.piece_captured == 0:
            # We check if the move was actually diagonal.
            # Forward moves differ by 8 or 16. Diagonals differ by 7 or 9.
            if abs(self.start_sq - self.end_sq) not in [8, 16]:
                 self.is_enpassant_move = True

        # 5. Detect Castling
        # Logic: If the King moves 2 squares sideways.
        if piece_type == 6: # 6 is King
            if abs(self.start_sq - self.end_sq) == 2:
                self.is_castle_move = True

        #unique ID
        #encodes the mve into a unique integer, packs the ordered pair into a single integer, for fast comparisons, hashing of moves
        self.move_id=self.start_sq*1000+self.end_sq
    
    def __eq__(self, other):
        """
        Docstring for __eq__
        
        :param self: self
        :param other: other move

        allows us to compare moves
        """
        if isinstance(other, Move): # first checks if its a Move object
            return self.move_id==other.move_id # checks if the move_id matches
        return False
    
    def get_chess_notation(self):
        """Returns the move in chess notation (e.g., e2e4)."""
        return self.get_rank_file(self.start_sq) + self.get_rank_file(self.end_sq)

    def get_rank_file(self, square_index):
        """Helper to convert a single index (0-63) to notation (e.g., a1)."""
        row = square_index // 8
        col = square_index % 8
        return self.cols_to_files[col] + self.rows_to_ranks[row] #using the dictionary to convert
