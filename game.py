# just for checking ui

import random

class Game:
    def __init__(self):
        pass

    def get_valid_player_move(self, board):
        """
        Return all valid moves for the player ('b' or 'B').
        Captures are mandatory if available.
        """
        captures = []
        regular_moves = []

        for i, piece in enumerate(board):
            if piece not in ('b', 'B'):
                continue

            row, col = divmod(i, 8)

            if piece == 'b':  # Normal piece - moves forward (up) only
                # Check captures first (mandatory)
                for dr, dc in [(-2, -2), (-2, 2)]:  # Forward diagonal captures
                    cap_row, cap_col = row + dr, col + dc
                    mid_row, mid_col = row + dr//2, col + dc//2
                    
                    if self._is_valid_position(cap_row, cap_col):
                        cap_idx = cap_row * 8 + cap_col
                        mid_idx = mid_row * 8 + mid_col
                        
                        if board[cap_idx] == 'e' and board[mid_idx] in ('y', 'Y'):
                            captures.append((i, cap_idx))
                
                # Regular moves (only if no captures available)
                for dr, dc in [(-1, -1), (-1, 1)]:  # Forward diagonal moves
                    new_row, new_col = row + dr, col + dc
                    
                    if self._is_valid_position(new_row, new_col):
                        new_idx = new_row * 8 + new_col
                        if board[new_idx] == 'e' and self.is_dark_square(new_idx):
                            regular_moves.append((i, new_idx))

            elif piece == 'B':  # King - can move/capture in all diagonal directions
                # Check all diagonal directions for king captures
                for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                    enemy_found = None
                    enemy_idx = None
                    
                    for dist in range(1, 8):
                        check_row = row + dr * dist
                        check_col = col + dc * dist
                        
                        if not self._is_valid_position(check_row, check_col):
                            break
                        
                        check_idx = check_row * 8 + check_col
                        current_piece = board[check_idx]
                        
                        if current_piece in ('y', 'Y'):
                            if enemy_found:
                                # Already found an enemy, can't jump over two
                                break
                            enemy_found = True
                            enemy_idx = check_idx
                        elif current_piece in ('b', 'B'):
                            # Can't jump over own pieces
                            break
                        elif current_piece == 'e':
                            if enemy_found:
                                # Valid landing square after capture
                                if self.is_dark_square(check_idx):
                                    captures.append((i, check_idx))
                            # Continue checking for more distant captures
                        
                # King regular moves (all diagonal directions)
                for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                    for dist in range(1, 8):
                        new_row = row + dr * dist
                        new_col = col + dc * dist
                        
                        if not self._is_valid_position(new_row, new_col):
                            break
                        
                        new_idx = new_row * 8 + new_col
                        
                        if board[new_idx] == 'e' and self.is_dark_square(new_idx):
                            regular_moves.append((i, new_idx))
                        else:
                            break  # Path blocked

        # Return captures if available (forced capture rule), otherwise regular moves
        return captures if captures else regular_moves

    def get_ai_move(self, board, player='y'):
        """
        Return a random valid move for AI ('y' or 'Y').
        Captures are mandatory if available.
        """
        captures = []
        regular_moves = []

        for i, piece in enumerate(board):
            if piece not in ('y', 'Y'):
                continue

            row, col = divmod(i, 8)

            if piece == 'y':  # Normal AI piece - moves down only
                # Check captures first (mandatory)
                for dr, dc in [(2, -2), (2, 2)]:  # Forward diagonal captures
                    cap_row, cap_col = row + dr, col + dc
                    mid_row, mid_col = row + dr//2, col + dc//2
                    
                    if self._is_valid_position(cap_row, cap_col):
                        cap_idx = cap_row * 8 + cap_col
                        mid_idx = mid_row * 8 + mid_col
                        
                        if board[cap_idx] == 'e' and board[mid_idx] in ('b', 'B'):
                            captures.append((i, cap_idx))
                
                # Regular moves
                for dr, dc in [(1, -1), (1, 1)]:  # Forward diagonal moves
                    new_row, new_col = row + dr, col + dc
                    
                    if self._is_valid_position(new_row, new_col):
                        new_idx = new_row * 8 + new_col
                        if board[new_idx] == 'e' and self.is_dark_square(new_idx):
                            regular_moves.append((i, new_idx))

            elif piece == 'Y':  # AI King
                # Check all diagonal directions for king captures
                for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                    enemy_found = None
                    enemy_idx = None
                    
                    for dist in range(1, 8):
                        check_row = row + dr * dist
                        check_col = col + dc * dist
                        
                        if not self._is_valid_position(check_row, check_col):
                            break
                        
                        check_idx = check_row * 8 + check_col
                        current_piece = board[check_idx]
                        
                        if current_piece in ('b', 'B'):
                            if enemy_found:
                                # Already found an enemy, can't jump over two
                                break
                            enemy_found = True
                            enemy_idx = check_idx
                        elif current_piece in ('y', 'Y'):
                            # Can't jump over own pieces
                            break
                        elif current_piece == 'e':
                            if enemy_found:
                                # Valid landing square after capture
                                if self.is_dark_square(check_idx):
                                    captures.append((i, check_idx))
                            # Continue checking for more distant captures
                
                # King regular moves
                for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                    for dist in range(1, 8):
                        new_row = row + dr * dist
                        new_col = col + dc * dist
                        
                        if not self._is_valid_position(new_row, new_col):
                            break
                        
                        new_idx = new_row * 8 + new_col
                        
                        if board[new_idx] == 'e' and self.is_dark_square(new_idx):
                            regular_moves.append((i, new_idx))
                        else:
                            break

        possible_moves = captures if captures else regular_moves
        
        if possible_moves:
            return random.choice(possible_moves)
        return None

    def _is_valid_position(self, row, col):
        """Check if position is within board boundaries."""
        return 0 <= row < 8 and 0 <= col < 8

    def is_dark_square(self, index):
        """Check if square is a dark square (playable)."""
        row, col = divmod(index, 8)
        return (row + col) % 2 == 1

    def reset(self):
        """Reset game state if needed."""
        pass