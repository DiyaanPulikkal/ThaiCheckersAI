import random

class Game:
    def __init__(self):
        pass

    def get_valid_player_move(self, board):
        """
        Return all valid moves for the player ('b' or 'B').
        Captures are mandatory if available.
        Multi-jump captures are allowed.
        """
        captures = []
        regular_moves = []

        for i, piece in enumerate(board):
            if piece not in ('b', 'B'):
                continue

            # Get all possible capture sequences from this piece
            capture_sequences = self._find_capture_sequences(board, i, piece)
            if capture_sequences:
                captures.extend(capture_sequences)

            # Get regular moves (only if no captures available)
            row, col = divmod(i, 8)

            if piece == 'b':  # Normal piece - moves forward (up) only
                for dr, dc in [(-1, -1), (-1, 1)]:  # Forward diagonal moves
                    new_row, new_col = row + dr, col + dc
                    
                    if self._is_valid_position(new_row, new_col):
                        new_idx = new_row * 8 + new_col
                        if board[new_idx] == 'e' and self.is_dark_square(new_idx):
                            regular_moves.append((i, new_idx))

            elif piece == 'B':  # King - can move in all diagonal directions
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

    def _find_capture_sequences(self, board, start_idx, piece):
        """Find all possible capture sequences (including multi-jumps) from a position."""
        sequences = []
        visited_captures = set()
        
        def dfs(pos, path, temp_board, captured_set):
            """Depth-first search to find all capture sequences."""
            found_capture = False
            row, col = divmod(pos, 8)
            
            if piece in ('b', 'B'):  # Player pieces
                if piece == 'b':  # Normal piece
                    directions = [(-2, -2), (-2, 2)]  # Forward only
                else:  # King
                    directions = []
                    # King can capture at any distance in all diagonal directions
                    for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                        for dist in range(2, 8):
                            directions.append((dr * dist, dc * dist))
                
                for dr, dc in directions:
                    cap_row, cap_col = row + dr, col + dc
                    
                    if not self._is_valid_position(cap_row, cap_col):
                        continue
                    
                    cap_idx = cap_row * 8 + cap_col
                    
                    # Check if destination is empty
                    if temp_board[cap_idx] != 'e':
                        continue
                    
                    # Find the captured piece(s) along the path
                    captured_piece = None
                    captured_idx = None
                    
                    if piece == 'b':  # Normal piece - simple jump
                        mid_row, mid_col = row + dr//2, col + dc//2
                        mid_idx = mid_row * 8 + mid_col
                        
                        if temp_board[mid_idx] in ('y', 'Y') and mid_idx not in captured_set:
                            captured_piece = temp_board[mid_idx]
                            captured_idx = mid_idx
                    
                    else:  # King - can jump over enemy at any point in path
                        step_row = 1 if dr > 0 else -1
                        step_col = 1 if dc > 0 else -1
                        r, c = row + step_row, col + step_col
                        
                        while (r, c) != (cap_row, cap_col):
                            idx = r * 8 + c
                            
                            if temp_board[idx] in ('y', 'Y') and idx not in captured_set:
                                if captured_idx is None:
                                    captured_piece = temp_board[idx]
                                    captured_idx = idx
                                else:
                                    # Can't jump over two pieces
                                    captured_idx = None
                                    break
                            elif temp_board[idx] in ('b', 'B'):
                                # Can't jump over own pieces
                                captured_idx = None
                                break
                            
                            r += step_row
                            c += step_col
                    
                    if captured_idx is not None:
                        found_capture = True
                        
                        # Create a new board state with the capture
                        new_board = temp_board[:]
                        new_board[cap_idx] = piece
                        new_board[pos] = 'e'
                        new_board[captured_idx] = 'e'
                        
                        new_captured = captured_set | {captured_idx}
                        new_path = path + [cap_idx]
                        
                        # Recursively look for more captures from the new position
                        dfs(cap_idx, new_path, new_board, new_captured)
            
            # If no more captures possible, save this sequence
            if not found_capture and len(path) > 1:
                sequences.append((start_idx, path[-1]))
        
        # Start DFS from the initial position
        dfs(start_idx, [start_idx], board, set())
        
        return sequences

    def get_ai_move(self, board, player='y'):
        """
        Return a random valid move for AI ('y' or 'Y').
        Captures are mandatory if available.
        Multi-jump captures are allowed.
        """
        captures = []
        regular_moves = []

        for i, piece in enumerate(board):
            if piece not in ('y', 'Y'):
                continue

            # Get all possible capture sequences from this piece
            capture_sequences = self._find_ai_capture_sequences(board, i, piece)
            if capture_sequences:
                captures.extend(capture_sequences)

            # Get regular moves (only if no captures available)
            row, col = divmod(i, 8)

            if piece == 'y':  # Normal AI piece - moves down only
                for dr, dc in [(1, -1), (1, 1)]:  # Forward diagonal moves
                    new_row, new_col = row + dr, col + dc
                    
                    if self._is_valid_position(new_row, new_col):
                        new_idx = new_row * 8 + new_col
                        if board[new_idx] == 'e' and self.is_dark_square(new_idx):
                            regular_moves.append((i, new_idx))

            elif piece == 'Y':  # AI King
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

    def _find_ai_capture_sequences(self, board, start_idx, piece):
        """Find all possible AI capture sequences (including multi-jumps)."""
        sequences = []
        
        def dfs(pos, path, temp_board, captured_set):
            """Depth-first search to find all capture sequences."""
            found_capture = False
            row, col = divmod(pos, 8)
            
            if piece in ('y', 'Y'):  # AI pieces
                if piece == 'y':  # Normal piece
                    directions = [(2, -2), (2, 2)]  # Forward only
                else:  # King
                    directions = []
                    for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                        for dist in range(2, 8):
                            directions.append((dr * dist, dc * dist))
                
                for dr, dc in directions:
                    cap_row, cap_col = row + dr, col + dc
                    
                    if not self._is_valid_position(cap_row, cap_col):
                        continue
                    
                    cap_idx = cap_row * 8 + cap_col
                    
                    if temp_board[cap_idx] != 'e':
                        continue
                    
                    captured_piece = None
                    captured_idx = None
                    
                    if piece == 'y':  # Normal piece
                        mid_row, mid_col = row + dr//2, col + dc//2
                        mid_idx = mid_row * 8 + mid_col
                        
                        if temp_board[mid_idx] in ('b', 'B') and mid_idx not in captured_set:
                            captured_piece = temp_board[mid_idx]
                            captured_idx = mid_idx
                    
                    else:  # King
                        step_row = 1 if dr > 0 else -1
                        step_col = 1 if dc > 0 else -1
                        r, c = row + step_row, col + step_col
                        
                        while (r, c) != (cap_row, cap_col):
                            idx = r * 8 + c
                            
                            if temp_board[idx] in ('b', 'B') and idx not in captured_set:
                                if captured_idx is None:
                                    captured_piece = temp_board[idx]
                                    captured_idx = idx
                                else:
                                    captured_idx = None
                                    break
                            elif temp_board[idx] in ('y', 'Y'):
                                captured_idx = None
                                break
                            
                            r += step_row
                            c += step_col
                    
                    if captured_idx is not None:
                        found_capture = True
                        
                        new_board = temp_board[:]
                        new_board[cap_idx] = piece
                        new_board[pos] = 'e'
                        new_board[captured_idx] = 'e'
                        
                        new_captured = captured_set | {captured_idx}
                        new_path = path + [cap_idx]
                        
                        dfs(cap_idx, new_path, new_board, new_captured)
            
            if not found_capture and len(path) > 1:
                sequences.append((start_idx, path[-1]))
        
        dfs(start_idx, [start_idx], board, set())
        
        return sequences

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