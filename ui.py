import pygame
import sys
import os
import time

WHITE = (255, 255, 255)
BUTTON_COLOR = (127, 114, 99)
PLAYER_COLOR = (164, 215, 230)
AI_COLOR = (230, 221, 164)
BOARD_DARK = (77, 77, 77)
BOARD_LIGHT = (208, 180, 145)
TEXT_DARK = (40, 40, 40)

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
BOARD_TILES = 8

class Button:
    def __init__(self, rect, label, font, callback=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font
        self.callback = callback

    def draw(self, surf):
        pygame.draw.rect(surf, BUTTON_COLOR, self.rect, border_radius=12)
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
        self.valid_moves = []
        self.ai_thinking = False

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
            Button((menu_x, start_y, btn_w, btn_h), "Play", self.font_medium, callback=self.start_game),
            Button((menu_x, start_y + (btn_h + spacing), btn_w, btn_h), "Instructions", self.font_medium, callback=self.show_instructions),
            Button((menu_x, start_y + 2*(btn_h + spacing), btn_w, btn_h), "Exit", self.font_medium, callback=self.quit_game)
        ]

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
    # Game state checking
    # -----------------------------
    def check_game_over(self):
        """Check if game is over and update state accordingly."""
        player_pieces = sum(1 for p in self.board if p in ('b', 'B'))
        ai_pieces = sum(1 for p in self.board if p in ('y', 'Y'))
        
        if ai_pieces == 0:
            self.state = "victory"
            self.ai_thinking = False
            return True
        elif player_pieces == 0:
            self.state = "defeat"
            self.ai_thinking = False
            return True
        
        return False

    # -----------------------------
    # Input handling
    # -----------------------------
    def on_board_click(self, pos):
        if self.ai_thinking or self.state != "playing":
            return
        x, y = pos
        col = (x - self.board_left) // self.tile_size
        row = (y - self.board_top) // self.tile_size
        idx = row * BOARD_TILES + col
        if not (0 <= idx < 64): return

        piece = self.board[idx]
        if self.selected_index is None:
            if piece in ('b', 'B'):
                self.selected_index = idx
                if hasattr(self.game, "get_valid_player_move"):
                    self.valid_moves = self.game.get_valid_player_move(self.board)
        else:
            if (self.selected_index, idx) in self.valid_moves:
                self.move_piece(self.selected_index, idx)
                self.player_move_count += 1
                self.selected_index = None
                self.valid_moves = []
                
                # Check for game over after player move
                if not self.check_game_over():
                    self.switch_turn()
            else:
                self.selected_index = None
                self.valid_moves = []

    def move_piece(self, src, dst):
        piece = self.board[src]
        src_row, src_col = divmod(src, 8)
        dst_row, dst_col = divmod(dst, 8)
        
        # Calculate movement deltas
        row_diff = abs(dst_row - src_row)
        col_diff = abs(dst_col - src_col)
        
        # Determine if this is a capture move
        is_capture = row_diff > 1 or col_diff > 1
        
        if is_capture:
            row_step = 1 if dst_row > src_row else -1
            col_step = 1 if dst_col > src_col else -1
            
            if piece in ('B', 'Y'):  # King capture logic
                r, c = src_row + row_step, src_col + col_step
                captured = None
                
                # Traverse the diagonal path
                while (r, c) != (dst_row, dst_col):
                    idx = r * 8 + c
                    curr_piece = self.board[idx]
                    
                    if curr_piece == 'e':
                        # Empty square, continue
                        pass
                    elif curr_piece.lower() == piece.lower():
                        # Can't jump over own pieces
                        return False
                    else:
                        # Enemy piece
                        if captured is not None:
                            # Already found one enemy, can't jump over two
                            return False
                        captured = idx
                    
                    r += row_step
                    c += col_step
                
                # Remove captured piece if found
                if captured is not None:
                    self.board[captured] = 'e'
                    if piece.lower() == 'b':
                        self.player_captured_pieces += 1
                    else:
                        self.ai_captured_pieces += 1
            
            else:  # Normal piece capture (must be exactly 2 squares diagonally)
                if row_diff == 2 and col_diff == 2:
                    mid_row = (src_row + dst_row) // 2
                    mid_col = (src_col + dst_col) // 2
                    mid_idx = mid_row * 8 + mid_col
                    mid_piece = self.board[mid_idx]
                    
                    # Check if there's an enemy piece to capture
                    if mid_piece != 'e' and mid_piece.lower() != piece.lower():
                        self.board[mid_idx] = 'e'
                        if piece == 'b':
                            self.player_captured_pieces += 1
                        else:
                            self.ai_captured_pieces += 1
                    else:
                        return False
                else:
                    return False
        
        # Execute the move
        self.board[dst] = piece
        self.board[src] = 'e'
        
        # Check for king promotion
        if piece == 'b' and dst_row == 0:
            self.board[dst] = 'B'
        elif piece == 'y' and dst_row == 7:
            self.board[dst] = 'Y'
        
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
        if hasattr(self.game, "get_ai_move"):
            move = self.game.get_ai_move(self.board, 'y')
            if move:
                src, dst = move
                self.move_piece(src, dst)
                self.ai_move_count += 1
                
                # Check for game over after AI move
                if not self.check_game_over():
                    self.current_player = 'b'
                    self.ai_thinking = False
            else:
                # AI has no valid moves - player wins
                self.state = "victory"
                self.ai_thinking = False
        else:
            self.ai_thinking = False
            self.current_player = 'b'

    # -----------------------------
    # Event dispatching
    # -----------------------------
    def handle_event(self, event):
        if self.state == "menu":
            if self.showing_instruction:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.draw_instruction_popup()
            else:
                for b in self.menu_buttons:
                    b.handle_event(event)
        elif self.state == "playing":
            self.btn_restart.handle_event(event)
            self.btn_menu.handle_event(event)
            if event.type == pygame.MOUSEBUTTONDOWN and self.point_in_board(event.pos):
                self.on_board_click(event.pos)
        elif self.state in ("victory", "defeat"):
            self.ov_btn_restart.handle_event(event)
            self.ov_btn_menu.handle_event(event)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.state == "menu":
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
        if hasattr(self.game, "reset"):
            self.game.reset()
        self.board = self.create_initial_board()
        self.player_move_count = 0
        self.ai_move_count = 0
        self.player_captured_pieces = 0
        self.ai_captured_pieces = 0
        self.current_player = 'b'
        self.selected_index = None
        self.valid_moves = []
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
            "• Move diagonally forward one step on dark squares.",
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

    def quit_game(self):
        self.running = False

    def restart_game(self):
        if hasattr(self.game, "reset"):
            self.game.reset()
        self.board = self.create_initial_board()
        self.player_move_count = 0
        self.ai_move_count = 0
        self.player_captured_pieces = 0
        self.ai_captured_pieces = 0
        self.current_player = 'b'
        self.selected_index = None
        self.valid_moves = []
        self.ai_thinking = False
        self.state = "playing"

    def back_to_menu(self):
        self.state = "menu"

    # -----------------------------
    # Drawing
    # -----------------------------
    def draw_menu(self):
        if self.logo_img:
            logo_x = self.screen_w // 2 - self.logo_img.get_width() // 2
            self.screen.blit(self.logo_img, (logo_x, int(self.screen_h*0.1)))
        for b in self.menu_buttons:
            b.draw(self.screen)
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
        ai_label = self.font_small.render("AI: Yellow", True, TEXT_DARK)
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

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()
        sys.exit()