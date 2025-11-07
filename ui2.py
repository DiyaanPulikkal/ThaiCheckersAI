import pygame
import sys
import os

WHITE = (255, 255, 255)
BUTTON_COLOR = (127, 114, 99)
BUTTON_SELECTED = (100, 180, 100)
PLAYER_COLOR = (164, 215, 230)
AI_COLOR = (230, 221, 164)
BOARD_DARK = (77, 77, 77)
BOARD_LIGHT = (208, 180, 145)
TEXT_DARK = (40, 40, 40)
HIGHLIGHT_COLOR = (100, 200, 100, 128)
MUST_CAPTURE_GLOW = (255, 50, 50)  # Red glow for pieces that must capture

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
BOARD_TILES = 8

class Button:
    def __init__(self, rect, label, font, callback=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font
        self.callback = callback

    def draw(self, surf, selected=False):
        color = BUTTON_SELECTED if selected else BUTTON_COLOR
        pygame.draw.rect(surf, color, self.rect, border_radius=12)
        text = self.font.render(self.label, True, WHITE)
        surf.blit(text, text.get_rect(center=self.rect.center))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos) and self.callback:
                self.callback()

class GameUI:
    def __init__(self, game):
        pygame.init()
        self.game = game

        # -----------------------------
        # Game state variables
        # -----------------------------
        self.board = self.create_initial_board()
        self.player_move_count = 0
        self.ai_move_count = 0
        self.player_captured_pieces = 0
        self.ai_captured_pieces = 0

        self.current_player = 'b'
        self.selected_index = None
        self.selected_move = None
        self.valid_moves = []
        self.possible_moves_for_selection = []  # Multiple moves with same src/dst
        self.ai_thinking = False
        self.glow_animation = 0  # For pulsing glow effect

        # -----------------------------
        # Display setup
        # -----------------------------
        pygame.display.set_caption("Thai Checkers")
        self.screen_w, self.screen_h = 960, 600
        self.screen = pygame.display.set_mode((self.screen_w, self.screen_h))

        self.font_large = self.load_font(32)
        self.font_medium = self.load_font(20)
        self.font_small = self.load_font(18)

        self.logo_img = self.load_image("logo.png", (180, 210))
        self.trophy_img = self.load_image("trophy.png", (120, 120))
        self.ghost_img = self.load_image("ghost.png", (100, 120))

        # Board positioning
        self.board_size = int(min(self.screen_w, self.screen_h) * 0.65)
        self.tile_size = self.board_size // BOARD_TILES
        self.board_size = self.tile_size * BOARD_TILES
        self.board_left = (self.screen_w - self.board_size) // 2
        self.board_top = int(self.screen_h * 0.16)

        # Menu buttons
        btn_w, btn_h = 260, 56
        menu_x = self.screen_w // 2 - btn_w // 2
        start_y = int(self.screen_h * 0.52)
        spacing = 18
        self.menu_buttons = [
            Button((menu_x, start_y, btn_w, btn_h), "Play", self.font_medium, callback=self.show_difficulty_select),
            Button((menu_x, start_y + (btn_h + spacing), btn_w, btn_h), "Instructions", self.font_medium, callback=self.show_instructions),
            Button((menu_x, start_y + 2*(btn_h + spacing), btn_w, btn_h), "Exit", self.font_medium, callback=self.quit_game)
        ]

        # Difficulty selection buttons
        diff_btn_w, diff_btn_h = 200, 50
        diff_x = self.screen_w // 2 - diff_btn_w // 2
        diff_start_y = int(self.screen_h * 0.35)
        diff_spacing = 15
        self.difficulty_buttons = [
            Button((diff_x, diff_start_y, diff_btn_w, diff_btn_h), "Easy", self.font_medium, callback=lambda: self.select_difficulty('easy')),
            Button((diff_x, diff_start_y + (diff_btn_h + diff_spacing), diff_btn_w, diff_btn_h), "Medium", self.font_medium, callback=lambda: self.select_difficulty('medium')),
            Button((diff_x, diff_start_y + 2*(diff_btn_h + diff_spacing), diff_btn_w, diff_btn_h), "Hard", self.font_medium, callback=lambda: self.select_difficulty('hard'))
        ]
        
        # Back button for difficulty screen
        self.diff_back_button = Button((diff_x, diff_start_y + 3*(diff_btn_h + diff_spacing), diff_btn_w, diff_btn_h), 
                                       "Back", self.font_medium, callback=self.back_to_menu_from_difficulty)

        # In-game buttons
        btn_w, btn_h = 150, 46
        padding = 20
        gap = 10
        self.btn_restart = Button((self.screen_w - btn_w - padding,
                                   self.screen_h - btn_h - padding,
                                   btn_w, btn_h),
                                   "Restart", self.font_small, callback=self.restart_game)
        self.btn_menu = Button((self.screen_w - btn_w - padding,
                                self.screen_h - (btn_h * 2) - gap - padding,
                                btn_w, btn_h),
                                "Main Menu", self.font_small, callback=self.back_to_menu)

        # Overlay buttons for victory/defeat
        overlay_w = int(self.board_size * 1.2)  
        overlay_h = int(self.board_size * 1.1)   
        overlay_x = self.screen_w // 2 - overlay_w // 2
        overlay_y = self.board_top + (self.board_size // 2 - overlay_h // 2)
        self.overlay_rect = pygame.Rect(overlay_x, overlay_y, overlay_w, overlay_h)

        self.ov_btn_restart = Button((overlay_x + 36, overlay_y + overlay_h - 84, 140, 44), 
                                      "Restart", self.font_small, callback=self.restart_game)
        self.ov_btn_menu = Button((overlay_x + overlay_w - 36 - 140, overlay_y + overlay_h - 84, 140, 44), 
                                   "Main Menu", self.font_small, callback=self.back_to_menu)

        # UI state
        self.state = "menu"
        self.showing_instruction = False
        self.showing_difficulty_select = False
        self.showing_move_choice = False
        self.move_choice_buttons = []
        self.running = True

        self.main_loop()

    # -----------------------------
    # Board creation
    # -----------------------------
    def create_initial_board(self):
        return [
            'e','y','e','y','e','y','e','y',
            'y','e','y','e','y','e','y','e',
            'e','e','e','e','e','e','e','e',
            'e','e','e','e','e','e','e','e',
            'e','e','e','e','e','e','e','e',
            'e','e','e','e','e','e','e','e',
            'e','b','e','b','e','b','e','b',
            'b','e','b','e','b','e','b','e'
        ]

    # -----------------------------
    # Helper methods for piece highlighting
    # -----------------------------
    def get_pieces_that_must_capture(self):
        """Returns set of indices for pieces that have capture moves available."""
        if self.current_player != 'b':
            return set()
        
        capture_pieces = set()
        for move in self.valid_moves:
            src, dst, captured = move
            if len(captured) > 0:  # This is a capture move
                capture_pieces.add(src)
        
        return capture_pieces

    def has_any_captures(self):
        """Check if any valid moves are captures."""
        return any(len(captured) > 0 for _, _, captured in self.valid_moves)

    def convert_index_to_position_text(self, idx):
        """Convert board index to chess-like notation (e.g., A1, B2)."""
        row = idx // 8
        col = idx % 8
        return f"{chr(65 + col)}{8 - row}"

    # -----------------------------
    # Difficulty selection
    # -----------------------------
    def show_difficulty_select(self):
        self.showing_difficulty_select = True

    def back_to_menu_from_difficulty(self):
        self.showing_difficulty_select = False

    def select_difficulty(self, difficulty):
        self.game.set_difficulty(difficulty)
        self.showing_difficulty_select = False
        self.start_game()

    # -----------------------------
    # Game state checking
    # -----------------------------
    def check_game_over(self):
        """Check if game is over and update state accordingly."""
        player_pieces = sum(1 for p in self.board if p in ('b', 'B'))
        ai_pieces = sum(1 for p in self.board if p in ('y', 'Y'))
        
        # Check if either player has no pieces left
        if ai_pieces == 0:
            self.state = "victory"
            self.ai_thinking = False
            return True
        elif player_pieces == 0:
            self.state = "defeat"
            self.ai_thinking = False
            return True
        
        if self.player_move_count >= 100 and self.ai_move_count >= 100:
            self.state = "defeat"
            self.ai_thinking = False
            return True
        
        # Check if current player has no valid moves
        if self.current_player == 'b':
            moves = self.game.get_valid_player_moves(self.board)
            if len(moves) == 0:
                self.state = "defeat"
                self.ai_thinking = False
                return True
        else:  # AI turn
            move = self.game.get_ai_move(self.board)
            if move is None:
                self.state = "victory"
                self.ai_thinking = False
                return True
        
        return False

    # -----------------------------
    # Input handling
    # -----------------------------
    def on_board_click(self, pos):
        if self.ai_thinking or self.state != "playing" or self.showing_move_choice:
            return
        x, y = pos
        col = (x - self.board_left) // self.tile_size
        row = (y - self.board_top) // self.tile_size
        idx = row * BOARD_TILES + col
        if not (0 <= idx < 64): return

        piece = self.board[idx]
        
        # Check if there are any captures available
        has_captures = self.has_any_captures()
        pieces_that_must_capture = self.get_pieces_that_must_capture()
        
        if self.selected_index is None:
            if piece in ('b', 'B'):
                # If there are captures available, only allow selecting pieces that can capture
                if has_captures and idx not in pieces_that_must_capture:
                    return  # Don't allow selecting this piece
                
                self.selected_index = idx
                self.valid_moves = self.game.get_valid_player_moves(self.board)
        else:
            # Find all moves with this src and dst
            matching_moves = [(a, b, c) for (a, b, c) in self.valid_moves if (a, b) == (self.selected_index, idx)]
            
            if len(matching_moves) > 1:
                # Multiple moves with same src/dst - let player choose
                self.possible_moves_for_selection = matching_moves
                self.showing_move_choice = True
                self.create_move_choice_ui()
            elif len(matching_moves) == 1:
                # Single move - execute it
                self.selected_move = matching_moves[0]
                self.move_piece(self.selected_index, idx)
                self.player_move_count += 1
                self.selected_index = None
                self.valid_moves = []
                
                # Check for game over after player move
                if not self.check_game_over():
                    self.switch_turn()
            else:
                # Invalid move
                self.selected_index = None
                self.valid_moves = []

    def create_move_choice_ui(self):
        """Create buttons for choosing between multiple moves with improved labels."""
        self.move_choice_buttons = []
        box_w = 450
        box_h = 140 + len(self.possible_moves_for_selection) * 60
        box_x = (self.screen_w - box_w) // 2
        box_y = (self.screen_h - box_h) // 2
        
        btn_y = box_y + 70
        for i, move in enumerate(self.possible_moves_for_selection):
            src, dst, captured = move
            
            # Show the path of captured pieces
            captured_positions = [self.convert_index_to_position_text(idx) for idx in captured]
            captured_str = " → ".join(captured_positions)
            
            label = f"Capture via {captured_str}"
            
            btn = Button((box_x + 20, btn_y, box_w - 40, 50), label, self.font_small, 
                        callback=lambda m=move: self.choose_move(m))
            self.move_choice_buttons.append(btn)
            btn_y += 60

    def choose_move(self, move):
        """Execute the chosen move."""
        self.selected_move = move
        src, dst, _ = move
        self.move_piece(src, dst)
        self.player_move_count += 1
        self.selected_index = None
        self.valid_moves = []
        self.showing_move_choice = False
        self.possible_moves_for_selection = []
        self.move_choice_buttons = []
        
        # Check for game over after player move
        if not self.check_game_over():
            self.switch_turn()

    def move_piece(self, src, dst):
        """Move piece from src to dst, handling captures and promotions."""
        piece = self.board[src]
        captured_list = self.selected_move[2]
        
        if piece == 'b' and 0 <= dst < 8:
            piece = 'B'
        elif piece == 'y' and 56 <= dst < 64:
            piece = 'Y'

        # Track current position and whether piece has been promoted
        current_pos = src
        is_king = piece in ('B', 'Y')
        
        # Remove captured pieces and check for mid-move promotion
        for i, captured_idx in enumerate(captured_list):
            # Remove the captured piece
            self.board[captured_idx] = 'e'
            
            # Calculate next position after this capture
            # The piece jumps over the captured piece
            direction = captured_idx - current_pos
            next_pos = captured_idx + direction
            
            # Check if promotion happens at this intermediate position
            if not is_king:
                if self.current_player == 'b' and 0 <= next_pos < 8:
                    # Player piece reaches row 0 - promote to king
                    piece = 'B'
                    is_king = True
                elif self.current_player == 'y' and 56 <= next_pos < 64:
                    # AI piece reaches row 7 - promote to king
                    piece = 'Y'
                    is_king = True
            
            current_pos = next_pos
        
        # Update capture counts
        if self.current_player == 'b':
            self.player_captured_pieces += len(captured_list)
        else:
            self.ai_captured_pieces += len(captured_list)
        
        # Clear source and place piece at destination
        self.board[src] = 'e'
        self.board[dst] = piece
        
        return True

    def switch_turn(self):
        self.current_player = 'y' if self.current_player == 'b' else 'b'
        if self.current_player == 'y':
            self.ai_thinking = True
            pygame.time.set_timer(pygame.USEREVENT, 600)

    # -----------------------------
    # AI move
    # -----------------------------
    def handle_ai_turn(self):
        move = self.game.get_ai_move(self.board)
        if move is not None:
            src, dst, captured = move
            self.selected_move = move
            self.move_piece(src, dst)
            self.ai_move_count += 1
            
            # Check for game over after AI move
            if not self.check_game_over():
                self.current_player = 'b'
                self.ai_thinking = False
                # Update valid moves for highlighting
                self.valid_moves = self.game.get_valid_player_moves(self.board)
        else:
            # AI has no valid moves - player wins
            self.state = "victory"
            self.ai_thinking = False

    # -----------------------------
    # Event dispatching
    # -----------------------------
    def handle_event(self, event):
        if self.state == "menu":
            if self.showing_instruction:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.draw_instruction_popup()
            elif self.showing_difficulty_select:
                for b in self.difficulty_buttons:
                    b.handle_event(event)
                self.diff_back_button.handle_event(event)
            else:
                for b in self.menu_buttons:
                    b.handle_event(event)
        elif self.state == "playing":
            if self.showing_move_choice:
                for b in self.move_choice_buttons:
                    b.handle_event(event)
            else:
                self.btn_restart.handle_event(event)
                self.btn_menu.handle_event(event)
                if event.type == pygame.MOUSEBUTTONDOWN and self.point_in_board(event.pos):
                    self.on_board_click(event.pos)
        elif self.state in ("victory", "defeat"):
            self.ov_btn_restart.handle_event(event)
            self.ov_btn_menu.handle_event(event)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.showing_move_choice:
                    # Cancel move selection
                    self.showing_move_choice = False
                    self.possible_moves_for_selection = []
                    self.move_choice_buttons = []
                    self.selected_index = None
                    self.valid_moves = []
                elif self.showing_difficulty_select:
                    self.back_to_menu_from_difficulty()
                elif self.state == "menu":
                    self.quit_game()
                else:
                    self.back_to_menu()

    # -----------------------------
    # Helpers
    # -----------------------------
    def point_in_board(self, pos):
        x, y = pos
        return (self.board_left <= x < self.board_left + self.board_size) and (self.board_top <= y < self.board_top + self.board_size)

    def load_font(self, size):
        try:
            path = os.path.join(ASSETS_DIR, "Outfit-Regular.ttf")
            if os.path.exists(path):
                return pygame.font.Font(path, size)
        except:
            pass
        return pygame.font.SysFont(None, size)

    def load_image(self, filename, max_size=None):
        path = os.path.join(ASSETS_DIR, filename)
        try:
            img = pygame.image.load(path).convert_alpha()
            if max_size:
                img = pygame.transform.smoothscale(img, max_size)
            return img
        except:
            return None

    # -----------------------------
    # Menu actions
    # -----------------------------
    def start_game(self):
        self.board = self.create_initial_board()
        self.player_move_count = 0
        self.ai_move_count = 0
        self.player_captured_pieces = 0
        self.ai_captured_pieces = 0
        self.current_player = 'b'
        self.selected_index = None
        self.valid_moves = self.game.get_valid_player_moves(self.board)
        self.selected_move = None
        self.possible_moves_for_selection = []
        self.showing_move_choice = False
        self.move_choice_buttons = []
        self.ai_thinking = False
        self.state = "playing"

    def show_instructions(self):
        self.showing_instruction = True

    def close_instructions(self):
        self.showing_instruction = False

    def draw_instruction_popup(self):
        overlay = pygame.Surface((self.screen_w, self.screen_h))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        box_w, box_h = 600, 470
        box_x = (self.screen_w - box_w) // 2
        box_y = (self.screen_h - box_h) // 2
        pygame.draw.rect(self.screen, WHITE, (box_x, box_y, box_w, box_h), border_radius=16)

        title_text = self.font_large.render("How to Play Thai Checkers", True, (0,0,0))
        self.screen.blit(title_text, (box_x + box_w//2 - title_text.get_width()//2, box_y + 30))

        instructions = [
            "• The board is 8x8 with alternating colors.",
            "• Each player starts with 8 pieces — you (blue) vs AI (yellow).",
            "• Each player can walk at most 100 moves.",
            "• Capture by jumping over your opponent's piece.",
            "• You must capture if possible (forced capture rule).",
            "• When your piece reaches the opposite end, it becomes a King.",
            "• Kings can move and capture backward and forward.",
            "• The player who captures all opponent pieces wins!"
        ]
        y_offset = box_y + 100
        for line in instructions:
            text = self.font_small.render(line, True, (50,50,50))
            self.screen.blit(text, (box_x + 40, y_offset))
            y_offset += 35

        ok_btn_rect = pygame.Rect(box_x + box_w//2 - 60, box_y + box_h - 70, 120, 40)
        pygame.draw.rect(self.screen, BUTTON_COLOR, ok_btn_rect, border_radius=12)
        ok_text = self.font_small.render("OK", True, WHITE)
        self.screen.blit(ok_text, (ok_btn_rect.centerx - ok_text.get_width()//2,
                                    ok_btn_rect.centery - ok_text.get_height()//2))

        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()
        if ok_btn_rect.collidepoint(mouse_pos) and mouse_pressed[0]:
            self.close_instructions()

    def draw_difficulty_select(self):
        """Draw difficulty selection screen."""
        overlay = pygame.Surface((self.screen_w, self.screen_h))
        overlay.set_alpha(None)
        overlay.fill((255, 255, 255))
        self.screen.blit(overlay, (0, 0))
        
        title_text = self.font_large.render("Select Difficulty", True, TEXT_DARK)
        self.screen.blit(title_text, (self.screen_w//2 - title_text.get_width()//2, int(self.screen_h * 0.15)))
        
        current_difficulty = self.game.difficulty
        difficulty_names = ['easy', 'medium', 'hard']
        
        for i, btn in enumerate(self.difficulty_buttons):
            is_selected = (difficulty_names[i] == current_difficulty)
            btn.draw(self.screen, selected=is_selected)
        
        self.diff_back_button.draw(self.screen)

    def draw_move_choice_popup(self):
        """Draw popup for choosing between multiple moves."""
        overlay = pygame.Surface((self.screen_w, self.screen_h))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        box_w = 450
        box_h = 140 + len(self.possible_moves_for_selection) * 60
        box_x = (self.screen_w - box_w) // 2
        box_y = (self.screen_h - box_h) // 2
        pygame.draw.rect(self.screen, WHITE, (box_x, box_y, box_w, box_h), border_radius=16)

        title_text = self.font_medium.render("Choose Capture Direction", True, (0,0,0))
        self.screen.blit(title_text, (box_x + box_w//2 - title_text.get_width()//2, box_y + 25))

        for btn in self.move_choice_buttons:
            btn.draw(self.screen)

    def quit_game(self):
        self.running = False

    def restart_game(self):
        self.board = self.create_initial_board()
        self.player_move_count = 0
        self.ai_move_count = 0
        self.player_captured_pieces = 0
        self.ai_captured_pieces = 0
        self.current_player = 'b'
        self.selected_index = None
        self.valid_moves = self.game.get_valid_player_moves(self.board)
        self.possible_moves_for_selection = []
        self.showing_move_choice = False
        self.move_choice_buttons = []
        self.ai_thinking = False
        self.state = "playing"

    def back_to_menu(self):
        self.state = "menu"
        self.showing_difficulty_select = False

    # -----------------------------
    # Drawing
    # -----------------------------
    def draw_menu(self):
        if self.logo_img:
            logo_x = self.screen_w // 2 - self.logo_img.get_width() // 2
            self.screen.blit(self.logo_img, (logo_x, int(self.screen_h*0.1)))
        
        for b in self.menu_buttons:
            b.draw(self.screen)
        
        if self.showing_difficulty_select:
            self.draw_difficulty_select()
        
        if self.showing_instruction:
            self.draw_instruction_popup()

    def draw_game_screen(self):
        # Board shadow
        shadow_rect = pygame.Rect(self.board_left - 10, self.board_top - 10, 
                                   self.board_size + 20, self.board_size + 20)
        pygame.draw.rect(self.screen, (240, 240, 240), shadow_rect, border_radius=12)

        # Board squares
        for r in range(BOARD_TILES):
            for c in range(BOARD_TILES):
                color = BOARD_LIGHT if (r+c)%2==0 else BOARD_DARK
                rect = pygame.Rect(self.board_left + c*self.tile_size, 
                                   self.board_top + r*self.tile_size, 
                                   self.tile_size, self.tile_size)
                pygame.draw.rect(self.screen, color, rect)

        # Highlight valid destination squares if a piece is selected
        if self.selected_index is not None and not self.showing_move_choice:
            valid_dests = set([b for (a, b, _) in self.valid_moves if a == self.selected_index])
            for dest_idx in valid_dests:
                r, c = divmod(dest_idx, BOARD_TILES)
                rect = pygame.Rect(self.board_left + c*self.tile_size, 
                                   self.board_top + r*self.tile_size, 
                                   self.tile_size, self.tile_size)
                highlight_surf = pygame.Surface((self.tile_size, self.tile_size), pygame.SRCALPHA)
                highlight_surf.fill(HIGHLIGHT_COLOR)
                self.screen.blit(highlight_surf, rect)

        # Draw glowing effect for pieces that must capture
        pieces_that_must_capture = self.get_pieces_that_must_capture()
        if pieces_that_must_capture and not self.showing_move_choice:
            # Create pulsing effect
            pulse = abs((self.glow_animation % 60) - 30) / 30.0  # 0 to 1 and back
            glow_alpha = int(100 + 100 * pulse)
            
            for idx in pieces_that_must_capture:
                r, c = divmod(idx, BOARD_TILES)
                cx = self.board_left + c*self.tile_size + self.tile_size//2
                cy = self.board_top + r*self.tile_size + self.tile_size//2
                
                # Draw multiple rings for glow effect
                for ring in range(3):
                    radius = int(self.tile_size*0.45) + ring * 3
                    glow_surf = pygame.Surface((radius*2 + 10, radius*2 + 10), pygame.SRCALPHA)
                    alpha = glow_alpha - ring * 30
                    if alpha > 0:
                        pygame.draw.circle(glow_surf, (*MUST_CAPTURE_GLOW, alpha), 
                                         (radius + 5, radius + 5), radius, width=3)
                        self.screen.blit(glow_surf, (cx - radius - 5, cy - radius - 5))

        # Pieces
        for idx, val in enumerate(self.board):
            r, c = divmod(idx, BOARD_TILES)
            cx = self.board_left + c*self.tile_size + self.tile_size//2
            cy = self.board_top + r*self.tile_size + self.tile_size//2
            if val == 'b':
                pygame.draw.circle(self.screen, PLAYER_COLOR, (cx, cy), int(self.tile_size*0.38))
            elif val == 'y':
                pygame.draw.circle(self.screen, AI_COLOR, (cx, cy), int(self.tile_size*0.38))
            elif val == 'B':
                pygame.draw.circle(self.screen, PLAYER_COLOR, (cx, cy), int(self.tile_size*0.38))
                pygame.draw.circle(self.screen, WHITE, (cx, cy), int(self.tile_size*0.18), width=3)
            elif val == 'Y':
                pygame.draw.circle(self.screen, AI_COLOR, (cx, cy), int(self.tile_size*0.38))
                pygame.draw.circle(self.screen, WHITE, (cx, cy), int(self.tile_size*0.18), width=3)

        # Side status text
        offset = int(self.screen_w * 0.18)
        left_x = max(24, self.board_left - offset)
        
        # AI info (left)
        difficulty_name = self.game.difficulty.capitalize()
        ai_label = self.font_small.render(f"AI: Yellow ({difficulty_name})", True, TEXT_DARK)
        ai_moves = self.font_small.render(f"Move: {self.ai_move_count}", True, TEXT_DARK)
        ai_cap = self.font_small.render(f"Captured: {self.ai_captured_pieces}", True, TEXT_DARK)
        self.screen.blit(ai_label, (left_x, self.board_top + 6))
        self.screen.blit(ai_moves, (left_x, self.board_top + 28))
        self.screen.blit(ai_cap, (left_x, self.board_top + 50))

        # Player info (right)
        right_x = self.board_left + self.board_size + offset - 100
        p_label = self.font_small.render("Player: Blue", True, TEXT_DARK)
        p_moves = self.font_small.render(f"Move: {self.player_move_count}", True, TEXT_DARK)
        p_cap = self.font_small.render(f"Captured: {self.player_captured_pieces}", True, TEXT_DARK)
        self.screen.blit(p_label, (right_x, self.board_top + 6))
        self.screen.blit(p_moves, (right_x, self.board_top + 28))
        self.screen.blit(p_cap, (right_x, self.board_top + 50))

        # In-game buttons
        self.btn_restart.draw(self.screen)
        self.btn_menu.draw(self.screen)

        # Turn text (only show if game is still playing)
        if self.state == "playing":
            turn_text = "AI Thinking..." if self.ai_thinking else "Your Turn"
            turn_surf = self.font_small.render(turn_text, True, TEXT_DARK)
            self.screen.blit(turn_surf, (self.screen_w//2 - turn_surf.get_width()//2, 
                                          self.board_top + self.board_size + 12))
            
            # Show message if pieces must capture
            if pieces_that_must_capture and not self.ai_thinking:
                capture_msg = "Red glowing pieces MUST capture!"
                capture_surf = self.font_small.render(capture_msg, True, MUST_CAPTURE_GLOW)
                self.screen.blit(capture_surf, (self.screen_w//2 - capture_surf.get_width()//2, 
                                                self.board_top + self.board_size + 36))

        # Draw move choice popup if needed
        if self.showing_move_choice:
            self.draw_move_choice_popup()

    def draw_victory_overlay(self):
        # Semi-transparent darkening
        overlay = pygame.Surface((self.screen_w, self.screen_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        # White rounded panel
        pygame.draw.rect(self.screen, WHITE, self.overlay_rect, border_radius=12)
        pygame.draw.rect(self.screen, (230,230,230), self.overlay_rect, width=2, border_radius=12)

        # Trophy image
        if self.trophy_img:
            t_rect = self.trophy_img.get_rect(center=(self.overlay_rect.centerx, 
                                                        self.overlay_rect.top + 110))
            self.screen.blit(self.trophy_img, t_rect)

        # Texts
        title = self.font_large.render("Victory !", True, TEXT_DARK)
        sub = self.font_small.render("Congratulations, You Won!", True, TEXT_DARK)
        self.screen.blit(title, (self.overlay_rect.centerx - title.get_width()//2, 
                                 self.overlay_rect.top + 180))
        self.screen.blit(sub, (self.overlay_rect.centerx - sub.get_width()//2, 
                               self.overlay_rect.top + 230))

        # Stats
        moves_t = self.font_small.render(f"Move: {self.player_move_count}", True, TEXT_DARK)
        cap_t = self.font_small.render(f"Pieces Captured: {self.player_captured_pieces}", True, TEXT_DARK)
        self.screen.blit(moves_t, (self.overlay_rect.centerx - moves_t.get_width()//2, 
                                    self.overlay_rect.top + 270))
        self.screen.blit(cap_t, (self.overlay_rect.centerx - cap_t.get_width()//2, 
                                  self.overlay_rect.top + 294))

        # Draw overlay buttons
        self.ov_btn_restart.draw(self.screen)
        self.ov_btn_menu.draw(self.screen)

    def draw_defeat_overlay(self):
        # Semi-transparent darkening
        overlay = pygame.Surface((self.screen_w, self.screen_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        # White rounded panel
        pygame.draw.rect(self.screen, WHITE, self.overlay_rect, border_radius=12)
        pygame.draw.rect(self.screen, (230,230,230), self.overlay_rect, width=2, border_radius=12)

        # Ghost image
        if self.ghost_img:
            g_rect = self.ghost_img.get_rect(center=(self.overlay_rect.centerx, 
                                                       self.overlay_rect.top + 110))
            self.screen.blit(self.ghost_img, g_rect)

        # Texts
        title = self.font_large.render("Defeated", True, TEXT_DARK)
        sub = self.font_small.render("Game Over, You Lose!", True, TEXT_DARK)
        self.screen.blit(title, (self.overlay_rect.centerx - title.get_width()//2, 
                                 self.overlay_rect.top + 180))
        self.screen.blit(sub, (self.overlay_rect.centerx - sub.get_width()//2, 
                               self.overlay_rect.top + 230))

        # Stats
        moves_t = self.font_small.render(f"Move: {self.player_move_count}", True, TEXT_DARK)
        cap_t = self.font_small.render(f"Pieces Captured: {self.player_captured_pieces}", True, TEXT_DARK)
        self.screen.blit(moves_t, (self.overlay_rect.centerx - moves_t.get_width()//2, 
                                    self.overlay_rect.top + 270))
        self.screen.blit(cap_t, (self.overlay_rect.centerx - cap_t.get_width()//2, 
                                  self.overlay_rect.top + 294))

        # Draw overlay buttons
        self.ov_btn_restart.draw(self.screen)
        self.ov_btn_menu.draw(self.screen)

    # -----------------------------
    # Main loop
    # -----------------------------
    def main_loop(self):
        clock = pygame.time.Clock()
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit_game()
                elif event.type == pygame.USEREVENT and self.ai_thinking:
                    self.handle_ai_turn()
                    pygame.time.set_timer(pygame.USEREVENT, 0)
                self.handle_event(event)

            self.screen.fill(WHITE)
            if self.state == "menu":
                self.draw_menu()
            elif self.state == "playing":
                self.draw_game_screen()
            elif self.state == "victory":
                self.draw_game_screen()
                self.draw_victory_overlay()
            elif self.state == "defeat":
                self.draw_game_screen()
                self.draw_defeat_overlay()

            # Update animation counter for glow effect
            if self.state == "playing":
                self.glow_animation += 1

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()
        sys.exit()