import random
import time

class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [
            'e', 'y', 'e', 'y', 'e', 'y', 'e', 'y',
            'y', 'e', 'y', 'e', 'y', 'e', 'y', 'e',
            'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
            'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
            'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
            'e', 'e', 'e', 'e', 'e', 'e', 'e', 'e',
            'e', 'b', 'e', 'b', 'e', 'b', 'e', 'b',
            'b', 'e', 'b', 'e', 'b', 'e', 'b', 'e'
        ]
        self.ai_move_count = 0
        self.player_move_count = 0
        self.ai_captured_pieces = 0
        self.player_captured_pieces = 0
        self.ai_thinking = False
        self.selected_index = None
        self.current_turn = 'player'  # player starts

    # -----------------------------
    # Player click handler
    # -----------------------------
    def on_click(self, index):
        if self.current_turn != 'player':
            print("❌ Not your turn!")
            return

        piece = self.board[index]

        # Select your piece
        if self.selected_index is None:
            if piece in ('b', 'B'):
                self.selected_index = index
                print(f"🟦 Selected {piece} at {index}")
            else:
                print("❌ Invalid piece.")
        else:
            # Try to move
            moved = self.make_move(self.selected_index, index)
            if moved:
                self.selected_index = None
                self.switch_turn()
                self.ai_turn()
            else:
                self.selected_index = None

    # code below : move ai by yourself to check (don't forget to comment the upper on_click too)
                
    # def on_click(self, index):
    #     # Allow moving both sides manually for testing
    #     piece = self.board[index]

    #     # Select piece depending on whose turn it is
    #     if self.selected_index is None:
    #         # Can pick both player's or AI's pieces
    #         if piece in ('b', 'B', 'y', 'Y'):
    #             self.selected_index = index
    #             print(f"🟦 Selected {piece} at {index}")
    #         else:
    #             print("❌ Invalid piece.")
    #     else:
    #         # Try to move
    #         moved = self.make_move(self.selected_index, index)
    #         if moved:
    #             self.selected_index = None
    #             self.switch_turn()
    #         else:
    #             self.selected_index = None


    # -----------------------------
    # Turn switching
    # -----------------------------
    def switch_turn(self):
        self.current_turn = 'ai' if self.current_turn == 'player' else 'player'
        print(f"🔄 Turn switched to {self.current_turn}")

    # -----------------------------
    # AI turn simulation
    # -----------------------------
    def ai_turn(self):
        self.ai_thinking = True
        print("🤖 AI is thinking...")

        # Let the UI update before AI moves
        pygame = __import__("pygame")
        pygame.time.set_timer(pygame.USEREVENT, 500)  # small delay before AI acts

        # Move is executed when event is caught by UI (see next section)
        # We'll handle it through a new helper function below.

    def perform_ai_move(self):
        """Called after small delay to perform AI's move."""
        possible_moves = []
        for i, p in enumerate(self.board):
            if p in ('y', 'Y'):
                for d in [-9, -7, 7, 9]:  # diagonal directions
                    dst = i + d
                    if 0 <= dst < 64 and self.board[dst] == 'e' and self.is_dark_square(dst):
                        possible_moves.append((i, dst))

        if not possible_moves:
            print("AI has no valid moves!")
            return

        src, dst = random.choice(possible_moves)
        print(f"🤖 AI moves from {src} to {dst}")
        self.make_move(src, dst)
        self.switch_turn()
        self.ai_thinking = False

    # -----------------------------
    # Move & capture logic
    # -----------------------------
    def is_dark_square(self, index):
        row, col = divmod(index, 8)
        return (row + col) % 2 == 1

    def make_move(self, src, dst):
        piece = self.board[src]

        if self.board[dst] != 'e' or not self.is_dark_square(dst):
            print("❌ Invalid destination.")
            return False

        src_row, src_col = divmod(src, 8)
        dst_row, dst_col = divmod(dst, 8)
        dr, dc = dst_row - src_row, dst_col - src_col

        # Normal move
        if abs(dr) == 1 and abs(dc) == 1:
            if piece == 'b' and dr == -1 or piece == 'y' and dr == 1 or piece in ('B', 'Y'):
                self.move_piece(src, dst)
                return True
            return False

        # Capture move
        if abs(dr) == 2 and abs(dc) == 2:
            mid_row = (src_row + dst_row) // 2
            mid_col = (src_col + dst_col) // 2
            mid_index = mid_row * 8 + mid_col
            mid_piece = self.board[mid_index]

            if piece in ('b', 'B') and mid_piece in ('y', 'Y') or \
               piece in ('y', 'Y') and mid_piece in ('b', 'B'):
                print(f"💥 {piece} captures {mid_piece} at {mid_index}")
                self.board[mid_index] = 'e'
                if piece in ('b', 'B'):
                    self.player_captured_pieces += 1
                else:
                    self.ai_captured_pieces += 1
                self.move_piece(src, dst)
                return True

        return False

    def move_piece(self, src, dst):
        piece = self.board[src]
        self.board[src] = 'e'
        self.board[dst] = piece

        # Promotion
        row = dst // 8
        if piece == 'b' and row == 0:
            self.board[dst] = 'B'
            print("👑 Player King!")
        elif piece == 'y' and row == 7:
            self.board[dst] = 'Y'
            print("👑 AI King!")

        if piece in ('b', 'B'):
            self.player_move_count += 1
        else:
            self.ai_move_count += 1
