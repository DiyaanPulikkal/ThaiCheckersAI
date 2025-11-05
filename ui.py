import pygame
import sys
import os

WHITE = (255, 255, 255)
BUTTON_COLOR = (127, 114, 99)    # #7F7263
PLAYER_COLOR = (164, 215, 230)   # #A4D7E6
AI_COLOR = (230, 221, 164)       # #E6DDA4
BOARD_DARK = (77, 77, 77)        # #4D4D4D
BOARD_LIGHT = (208, 180, 145)    # #D0B491
TEXT_DARK = (40, 40, 40)

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

# -----------------------------
# Configuration (relative/layout)
# -----------------------------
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
            if self.rect.collidepoint(event.pos):
                if self.callback:
                    self.callback()

class GameUI:
    def __init__(self, game):
        pygame.init()
        self.game = game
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

       # Normal window (popup with close/minimize buttons)
        pygame.display.set_caption("Thai Checkers")

        # Window size (you can adjust these)
        self.screen_w, self.screen_h = 960, 600
        self.screen = pygame.display.set_mode((self.screen_w, self.screen_h))


        # Attempt to load Outfit font from assets, fallback to default
        self.font_large = pygame.font.Font("assets/Outfit-Regular.ttf", 32)
        self.font_medium = pygame.font.Font("assets/Outfit-Regular.ttf", 20)
        self.font_small = pygame.font.Font("assets/Outfit-Regular.ttf", 18)


        # Load images
        self.logo_img = self.load_image("logo.png", (180, 210))  # used in main menu
        self.trophy_img = self.load_image("trophy.png", (120, 120))
        self.ghost_img = self.load_image("ghost.png", (100, 120))

        # Keep UI state: "menu", "playing", "victory", "defeat"
        self.state = "menu"

        # Compute board size and layout (centered)
        self.board_size = int(min(self.screen_w, self.screen_h) * 0.65)  # board occupies ~55% of smaller screen dimension
        self.tile_size = self.board_size // BOARD_TILES
        self.board_size = self.tile_size * BOARD_TILES  # snap to exact tile pixels
        self.board_left = (self.screen_w - self.board_size) // 2
        self.board_top = int(self.screen_h * 0.16)  # slightly down from top

        # Buttons (positions follow your Figma: stacked center for menu; right for in-game)
        # Menu buttons (centered under logo)
        btn_w, btn_h = 260, 56
        menu_x = self.screen_w // 2 - btn_w // 2
        start_y = int(self.screen_h * 0.52)
        spacing = 18
        self.menu_buttons = [
            Button((menu_x, start_y, btn_w, btn_h), "Play", self.font_medium, callback=self.start_game),
            Button((menu_x, start_y + (btn_h + spacing), btn_w, btn_h), "Instructions", self.font_medium, callback=self.show_instructions),
            Button((menu_x, start_y + 2*(btn_h + spacing), btn_w, btn_h), "Exit", self.font_medium, callback=self.quit_game)
        ]

       # In-game buttons (bottom-right corner, stacked vertically)
        btn_w, btn_h = 150, 46
        padding = 20
        gap = 10  # space between buttons

        # Restart button (bottom-right)
        self.btn_restart = Button(
            (self.screen_w - btn_w - padding,
            self.screen_h - btn_h - padding,
            btn_w, btn_h),
            "Restart", self.font_small, callback=self.restart_game
        )

        # Main Menu button (above Restart)
        self.btn_menu = Button(
            (self.screen_w - btn_w - padding,
            self.screen_h - (btn_h * 2) - gap - padding,
            btn_w, btn_h),
            "Main Menu", self.font_small, callback=self.back_to_menu
        )

        # Turn indicator area (bottom center)
        self.turn_text_rect = pygame.Rect(0, self.board_top + self.board_size + 24, self.screen_w, 30)

        # Overlay buttons for victory/defeat
        overlay_w = int(self.board_size * 1.2)  
        overlay_h = int(self.board_size * 1.1)   
        overlay_x = self.screen_w // 2 - overlay_w // 2
        overlay_y = self.board_top + (self.board_size // 2 - overlay_h // 2)
        self.overlay_rect = pygame.Rect(overlay_x, overlay_y, overlay_w, overlay_h)

        # overlay buttons
        self.ov_btn_restart = Button((overlay_x + 36, overlay_y + overlay_h - 84, 140, 44), "Restart", self.font_small, callback=self.restart_game)
        self.ov_btn_menu = Button((overlay_x + overlay_w - 36 - 140, overlay_y + overlay_h - 84, 140, 44), "Main Menu", self.font_small, callback=self.back_to_menu)

        # For click handling
        self.running = True

        # Start main loop
        self.main_loop()

    # ---------------------------
    # Utilities: load font & images
    # ---------------------------
    def load_font(self, size):
        # Try to load "Outfit" font from assets; fallback to SysFont
        outfit_path = os.path.join(ASSETS_DIR, "Outfit-Regular.ttf")
        try:
            if os.path.exists(outfit_path):
                return pygame.font.Font(outfit_path, size)
            else:
                # fallback, try to use system 'Outfit' if available; else default
                return pygame.font.SysFont("Outfit", size) or pygame.font.SysFont(None, size)
        except Exception:
            return pygame.font.SysFont(None, size)

    def load_image(self, filename, max_size=None):
        path = os.path.join(ASSETS_DIR, filename)
        try:
            img = pygame.image.load(path).convert_alpha()
            if max_size:
                img = pygame.transform.smoothscale(img, max_size)
            return img
        except Exception:
            return None

    # ---------------------------
    # Main loop
    # ---------------------------
    def main_loop(self):
        clock = pygame.time.Clock()
        while self.running:
            for event in pygame.event.get():
                # global events
                if event.type == pygame.QUIT:
                    self.quit_game()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # ESC returns to main menu from anywhere
                        if self.state == "menu":
                            self.quit_game()
                        else:
                            self.back_to_menu()
                    # debug keys to show overlays quickly
                    # elif event.key == pygame.K_v:
                    #     self.state = "victory"
                    # elif event.key == pygame.K_d:
                    #     self.state = "defeat"

                # forward event to state-specific handlers
                self.handle_event(event)

            # draw depending on state
            self.screen.fill(WHITE)  # full-screen white background
            if self.state == "menu":
                self.draw_menu()
            elif self.state == "playing":
                self.draw_game_screen()
            elif self.state == "victory":
                self.draw_game_screen()  # draw board beneath
                self.draw_victory_overlay()
            elif self.state == "defeat":
                self.draw_game_screen()
                self.draw_defeat_overlay()

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()
        sys.exit()

    # ---------------------------
    # Event dispatching
    # ---------------------------
    def handle_event(self, event):
        if self.state == "menu":
            if getattr(self, "showing_instruction", False):
                # Allow OK button click inside the popup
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
        # --- Debug keys for testing popups ---
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_v:  # Press V to show Victory popup
                self.showing_victory = True
                self.showing_defeat = False
                print("DEBUG: Victory popup shown!")
            elif event.key == pygame.K_l:  # Press L to show Defeat popup
                self.showing_defeat = True
                self.showing_victory = False
                print("DEBUG: Defeat popup shown!")


    # ---------------------------
    # Menu drawing & callbacks
    # ---------------------------
    def draw_menu(self):
        # Draw logo center top
        if self.logo_img:
            logo_x = self.screen_w // 2 - self.logo_img.get_width() // 2
            self.screen.blit(self.logo_img, (logo_x, int(self.screen_h*0.1)))

        # Draw menu buttons
        for b in self.menu_buttons:
            b.draw(self.screen)

        # Draw instruction popup if showing
        if getattr(self, "showing_instruction", False):
            self.draw_instruction_popup()


    def start_game(self):
        # Called when Play pressed
        # reset game state if necessary (call game.__init__ or a provided reset)
        try:
            # if Game has a reset method prefer that
            if hasattr(self.game, "reset"):
                self.game.reset()
            else:
                # re-init the object by calling __init__ (works if safe)
                self.game.__init__()
        except Exception:
            pass
        self.state = "playing"

    def show_instructions(self):
        self.showing_instruction = True

    def close_instructions(self):
        self.showing_instruction = False

    def draw_instruction_popup(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((self.screen_w, self.screen_h))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        # White popup box
        box_w, box_h = 600, 470
        box_x = (self.screen_w - box_w) // 2
        box_y = (self.screen_h - box_h) // 2
        pygame.draw.rect(self.screen, (255, 255, 255), (box_x, box_y, box_w, box_h), border_radius=16)

        # Title
        title_text = self.font_large.render("How to Play Thai Checkers", True, (0, 0, 0))
        self.screen.blit(title_text, (box_x + box_w // 2 - title_text.get_width() // 2, box_y + 30))

        # Instructions text
        instructions = [
            "• The board is 8x8 with alternating colors.",
            "• Each player starts with 8 pieces — you (blue) vs AI (yellow).",
            "• Move diagonally forward one step on dark squares.",
            "• Capture by jumping over your opponent’s piece.",
            "• You must capture if possible (forced capture rule).",
            "• When your piece reaches the opposite end, it becomes a King.",
            "• Kings can move and capture backward and forward.",
            "• The player who captures all opponent pieces wins!"
        ]

        y_offset = box_y + 100
        for line in instructions:
            text = self.font_small.render(line, True, (50, 50, 50))
            self.screen.blit(text, (box_x + 40, y_offset))
            y_offset += 35

        # OK Button
        ok_btn_rect = pygame.Rect(box_x + box_w//2 - 60, box_y + box_h - 70, 120, 40)
        pygame.draw.rect(self.screen, (127, 114, 99), ok_btn_rect, border_radius=12)
        ok_text = self.font_small.render("OK", True, (255, 255, 255))
        self.screen.blit(ok_text, (ok_btn_rect.centerx - ok_text.get_width()//2,
                                ok_btn_rect.centery - ok_text.get_height()//2))

        # Handle click
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()
        if ok_btn_rect.collidepoint(mouse_pos) and mouse_pressed[0]:
            self.close_instructions()


    def quit_game(self):
        self.running = False

    # ---------------------------
    # In-game drawing
    # ---------------------------
    def draw_game_screen(self):
        # Draw board frame shadow
        shadow_rect = pygame.Rect(self.board_left - 10, self.board_top - 10, self.board_size + 20, self.board_size + 20)
        pygame.draw.rect(self.screen, (240, 240, 240), shadow_rect, border_radius=12)

        # Draw board squares
        for r in range(BOARD_TILES):
            for c in range(BOARD_TILES):
                color = BOARD_LIGHT if (r + c) % 2 == 0 else BOARD_DARK
                rect = pygame.Rect(self.board_left + c*self.tile_size, self.board_top + r*self.tile_size, self.tile_size, self.tile_size)
                pygame.draw.rect(self.screen, color, rect)

        # Draw pieces from game.board (flattened 64-length list)
        for idx, val in enumerate(self.game.board):
            r = idx // BOARD_TILES
            c = idx % BOARD_TILES
            center_x = self.board_left + c*self.tile_size + self.tile_size//2
            center_y = self.board_top + r*self.tile_size + self.tile_size//2
            if val == 'b': # Blue
                pygame.draw.circle(self.screen, PLAYER_COLOR, (center_x, center_y), int(self.tile_size*0.38))
            elif val == 'y': # Yellow
                pygame.draw.circle(self.screen, AI_COLOR, (center_x, center_y), int(self.tile_size*0.38))
            elif val == 'B':  # Blue King
                pygame.draw.circle(self.screen, PLAYER_COLOR, (center_x, center_y), int(self.tile_size*0.38))
                pygame.draw.circle(self.screen, WHITE, (center_x, center_y), int(self.tile_size*0.18), width=3)
            elif val == 'Y':  # Yellow King
                pygame.draw.circle(self.screen, AI_COLOR, (center_x, center_y), int(self.tile_size*0.38))
                pygame.draw.circle(self.screen, WHITE, (center_x, center_y), int(self.tile_size*0.18), width=3)

        # Side status text (small labels left and right of the board)
        offset = int(self.screen_w * 0.18)  # same distance from the board for both sides

        # AI info (left)
        left_x = self.board_left - offset
        left_x = max(24, left_x)
        ai_label = self.font_small.render(f"AI: Yellow", True, TEXT_DARK)
        ai_moves = self.font_small.render(f"Move: {self.game.ai_move_count}", True, TEXT_DARK)
        ai_cap = self.font_small.render(f"Captured: {self.game.ai_captured_pieces}", True, TEXT_DARK)
        self.screen.blit(ai_label, (left_x, self.board_top + 6))
        self.screen.blit(ai_moves, (left_x, self.board_top + 28))
        self.screen.blit(ai_cap, (left_x, self.board_top + 50))

        # Player info (right)
        right_x = self.board_left + self.board_size + offset - 100  # match distance from left side
        p_label = self.font_small.render(f"Player: Blue", True, TEXT_DARK)
        p_moves = self.font_small.render(f"Move: {self.game.player_move_count}", True, TEXT_DARK)
        p_cap = self.font_small.render(f"Captured: {self.game.player_captured_pieces}", True, TEXT_DARK)
        self.screen.blit(p_label, (right_x, self.board_top + 6))
        self.screen.blit(p_moves, (right_x, self.board_top + 28))
        self.screen.blit(p_cap, (right_x, self.board_top + 50))


        # Draw in-game buttons
        self.btn_restart.draw(self.screen)
        self.btn_menu.draw(self.screen)

        # Turn indicator bottom-center
        turn_text = "AI Thinking..." if getattr(self.game, "ai_thinking", False) else "Your Turn"
        turn_surf = self.font_small.render(turn_text, True, TEXT_DARK)
        self.screen.blit(turn_surf, (self.screen_w//2 - turn_surf.get_width()//2, self.board_top + self.board_size + 12))

    # ---------------------------
    # Overlay: Victory
    # ---------------------------
    def draw_victory_overlay(self):
        # Semi-transparent darkening
        overlay = pygame.Surface((self.screen_w, self.screen_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        # White rounded panel
        pygame.draw.rect(self.screen, WHITE, self.overlay_rect, border_radius=12)
        # Slight inner shadow border
        pygame.draw.rect(self.screen, (230,230,230), self.overlay_rect, width=2, border_radius=12)

        # Trophy image (centered top of panel)
        if self.trophy_img:
            t_rect = self.trophy_img.get_rect(center=(self.overlay_rect.centerx, self.overlay_rect.top + 110))
            self.screen.blit(self.trophy_img, t_rect)

        # Texts: Victory and subtitle
        title = self.font_large.render("Victory !", True, TEXT_DARK)
        sub = self.font_small.render("Congratulations, You Won!", True, TEXT_DARK)
        self.screen.blit(title, (self.overlay_rect.centerx - title.get_width()//2, self.overlay_rect.top + 180))
        self.screen.blit(sub, (self.overlay_rect.centerx - sub.get_width()//2, self.overlay_rect.top + 230))

        # Stats (moves and captured)
        moves_t = self.font_small.render(f"Move: {self.game.player_move_count}", True, TEXT_DARK)
        cap_t = self.font_small.render(f"Pieces Captured: {self.game.player_captured_pieces}", True, TEXT_DARK)
        self.screen.blit(moves_t, (self.overlay_rect.centerx - moves_t.get_width()//2, self.overlay_rect.top + 270))
        self.screen.blit(cap_t, (self.overlay_rect.centerx - cap_t.get_width()//2, self.overlay_rect.top + 294))

        # Draw overlay buttons
        self.ov_btn_restart.draw(self.screen)
        self.ov_btn_menu.draw(self.screen)

    # ---------------------------
    # Overlay: Defeat
    # ---------------------------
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
            g_rect = self.ghost_img.get_rect(center=(self.overlay_rect.centerx, self.overlay_rect.top + 110))
            self.screen.blit(self.ghost_img, g_rect)

        # Texts: Defeated and subtitle
        title = self.font_large.render("Defeated", True, TEXT_DARK)
        sub = self.font_small.render("Game Over, You Lose!", True, TEXT_DARK)
        self.screen.blit(title, (self.overlay_rect.centerx - title.get_width()//2, self.overlay_rect.top + 180))
        self.screen.blit(sub, (self.overlay_rect.centerx - sub.get_width()//2, self.overlay_rect.top + 230))

        # Stats
        moves_t = self.font_small.render(f"Move: {self.game.player_move_count}", True, TEXT_DARK)
        cap_t = self.font_small.render(f"Pieces Captured: {self.game.player_captured_pieces}", True, TEXT_DARK)
        self.screen.blit(moves_t, (self.overlay_rect.centerx - moves_t.get_width()//2, self.overlay_rect.top + 270))
        self.screen.blit(cap_t, (self.overlay_rect.centerx - cap_t.get_width()//2, self.overlay_rect.top + 294))

        # Draw overlay buttons
        self.ov_btn_restart.draw(self.screen)
        self.ov_btn_menu.draw(self.screen)

    # ---------------------------
    # Click helpers
    # ---------------------------
    def point_in_board(self, pos):
        x, y = pos
        return (self.board_left <= x < self.board_left + self.board_size) and (self.board_top <= y < self.board_top + self.board_size)

    def on_board_click(self, pos):
        # Convert screen pos to board index
        x, y = pos
        col = (x - self.board_left) // self.tile_size
        row = (y - self.board_top) // self.tile_size
        col = int(col); row = int(row)
        if 0 <= col < BOARD_TILES and 0 <= row < BOARD_TILES:
            index = row * BOARD_TILES + col
            # For now, we just print index. Connect this to game logic or Prolog calls.
            print(f"Board clicked: row={row}, col={col}, index={index}")
            # You will want to call a method on game to attempt a move:
            # e.g. self.game.handle_player_click(index)
            # If your game logic uses "from,to" pair selection, manage selection state here.
            if hasattr(self.game, "on_click"):
                try:
                    self.game.on_click(index)
                except Exception:
                    pass

    # ---------------------------
    # Game control callbacks
    # ---------------------------
    def restart_game(self):
        try:
            if hasattr(self.game, "reset"):
                self.game.reset()
            else:
                self.game.__init__()
        except Exception:
            pass
        self.state = "playing"

    def back_to_menu(self):
        self.state = "menu"

# End of UI file
