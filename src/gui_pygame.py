import pygame
import sys
import time
from src.board import Board
from src.ai import AIPlayer

# ==========================================
# 1. CẤU HÌNH & MÀU SẮC (WARM CREAM THEME)
# ==========================================
WIDTH, HEIGHT = 1200, 800
FPS = 60

# Colors
BG_MAIN      = (245, 237, 216)
BG_CARD      = (255, 255, 255)
BG_SURFACE   = (232, 224, 204)
ACCENT       = (200, 168, 75)
PRIMARY      = (139, 105, 20)
TEXT_MAIN    = (44, 42, 32)
TEXT_MUTED   = (140, 128, 100)
X_COLOR      = (214, 75, 75)
O_COLOR      = (58, 111, 204)
ACTIVE_CHIP  = (200, 168, 75)

pygame.init()
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Caro AI - Warm Cream")
CLOCK = pygame.time.Clock()

# Fonts (Sử dụng Segoe UI hoặc Fallback)
def get_font(size, bold=False):
    try:
        font_name = "segoeui" if sys.platform == "win32" else "arial"
        return pygame.font.SysFont(font_name, size, bold=bold)
    except:
        return pygame.font.Font(None, size)

FONT_S = get_font(12)
FONT_M = get_font(14)
FONT_L = get_font(16, bold=True)
FONT_XL = get_font(22, bold=True)
FONT_XXL = get_font(28, bold=True)

import math
class Icons:
    @staticmethod
    def grid(surface, color, center, size):
        s = size * 0.35
        gap = size * 0.1
        for i in [-1, 1]:
            for j in [-1, 1]:
                cx = center[0] + i * (s/2 + gap/2)
                cy = center[1] + j * (s/2 + gap/2)
                pygame.draw.rect(surface, color, (cx - s/2, cy - s/2, s, s), border_radius=2)
                
    @staticmethod
    def gear(surface, color, center, size):
        r = size * 0.3
        pygame.draw.circle(surface, color, center, r, max(1, int(size*0.1)))
        pygame.draw.circle(surface, color, center, r * 0.4)
        for i in range(8):
            angle = i * (math.pi / 4)
            r_inner = r * 0.8
            r_outer = r * 1.3
            pygame.draw.line(surface, color, 
                             (center[0] + math.cos(angle)*r_inner, center[1] + math.sin(angle)*r_inner),
                             (center[0] + math.cos(angle)*r_outer, center[1] + math.sin(angle)*r_outer), 
                             max(2, int(size*0.1)))

    @staticmethod
    def gamepad(surface, color, center, size, filled=True):
        w, h = size * 1.2, size * 0.8
        rect = pygame.Rect(center[0] - w/2, center[1] - h/2, w, h)
        if filled:
            pygame.draw.rect(surface, color, rect, border_radius=int(size*0.2))
            bg = BG_CARD
        else:
            pygame.draw.rect(surface, color, rect, width=2, border_radius=int(size*0.2))
            bg = color
            
        cx, cy = center[0] - w/5, center[1]
        s = size * 0.12
        pygame.draw.rect(surface, bg, (cx - s*1.5, cy - s/2, s*3, s))
        pygame.draw.rect(surface, bg, (cx - s/2, cy - s*1.5, s, s*3))
        
        bx, by = center[0] + w/5, center[1]
        pygame.draw.circle(surface, bg, (bx - s*1.2, by + s*0.8), s)
        pygame.draw.circle(surface, bg, (bx + s*1.2, by - s*0.8), s)

    @staticmethod
    def people(surface, color, center, size):
        pygame.draw.circle(surface, color, (center[0] + size*0.15, center[1] - size*0.1), size*0.12, 2)
        pygame.draw.arc(surface, color, (center[0] - size*0.1, center[1], size*0.5, size*0.4), 0, math.pi, 2)
        pygame.draw.circle(surface, color, (center[0] - size*0.15, center[1] + size*0.05), size*0.15)
        body_rect = pygame.Rect(center[0] - size*0.35, center[1] + size*0.25, size*0.4, size*0.2)
        pygame.draw.rect(surface, color, body_rect, border_radius=int(size*0.1))

    @staticmethod
    def robot(surface, color, center, size):
        w, h = size * 0.6, size * 0.5
        pygame.draw.line(surface, color, (center[0], center[1] - h/2), (center[0], center[1] - h), 2)
        pygame.draw.circle(surface, color, (center[0], center[1] - h), size*0.08)
        rect = pygame.Rect(center[0] - w/2, center[1] - h/2, w, h)
        pygame.draw.rect(surface, color, rect, border_radius=int(size*0.1))
        pygame.draw.circle(surface, BG_CARD, (center[0] - w/4, center[1] - h/6), size*0.08)
        pygame.draw.circle(surface, BG_CARD, (center[0] + w/4, center[1] - h/6), size*0.08)
        pygame.draw.line(surface, BG_CARD, (center[0] - w/4, center[1] + h/4), (center[0] + w/4, center[1] + h/4), 2)

    @staticmethod
    def clock(surface, color, center, size):
        r = size * 0.4
        pygame.draw.circle(surface, color, center, r, 2)
        pygame.draw.line(surface, color, center, (center[0], center[1] - r*0.5), 2)
        pygame.draw.line(surface, color, center, (center[0] + r*0.4, center[1] + r*0.2), 2)

    @staticmethod
    def chart(surface, color, center, size):
        w = size * 0.6
        h = size * 0.6
        bar_w = w / 4
        b1 = pygame.Rect(center[0] - w/2, center[1] + h/2 - h*0.6, bar_w, h*0.6)
        b2 = pygame.Rect(center[0] - bar_w/2, center[1] + h/2 - h, bar_w, h)
        b3 = pygame.Rect(center[0] + w/2 - bar_w, center[1] + h/2 - h*0.4, bar_w, h*0.4)
        for b in [b1, b2, b3]:
            pygame.draw.rect(surface, color, b, border_radius=2)
            
    @staticmethod
    def trophy(surface, color, center, size):
        w = size * 0.4
        h = size * 0.4
        pygame.draw.rect(surface, color, (center[0] - w*0.4, center[1] + h/2, w*0.8, size*0.1))
        pygame.draw.line(surface, color, (center[0], center[1]), (center[0], center[1] + h/2), max(2, int(size*0.1)))
        cup_rect = pygame.Rect(center[0] - w/2, center[1] - h, w, h*2)
        pygame.draw.arc(surface, color, cup_rect, math.pi, math.pi*2, max(2, int(size*0.1)))
        pygame.draw.line(surface, color, (center[0] - w/2, center[1]), (center[0] + w/2, center[1]), max(2, int(size*0.1)))
        pygame.draw.arc(surface, color, (center[0] - w*0.8, center[1] - h*0.5, w*0.6, h), math.pi/2, math.pi*1.5, 2)
        pygame.draw.arc(surface, color, (center[0] + w*0.2, center[1] - h*0.5, w*0.6, h), -math.pi/2, math.pi/2, 2)

# ==========================================
# 2. HELPER FUNCTIONS & UI COMPONENTS
# ==========================================
def draw_text(surface, text, font, color, x, y, align="left"):
    text_obj = font.render(text, True, color)
    rect = text_obj.get_rect()
    if align == "center":
        rect.center = (x, y)
    elif align == "right":
        rect.right = x
        rect.centery = y
    else:
        rect.topleft = (x, y)
    surface.blit(text_obj, rect)

class Button:
    def __init__(self, x, y, w, h, text, bg_color, text_color, font, border_radius=14, outline_color=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.bg_color = bg_color
        self.text_color = text_color
        self.font = font
        self.border_radius = border_radius
        self.outline_color = outline_color
        self.is_hovered = False

    def draw(self, surface):
        # Hover effect
        current_bg = self.bg_color
        if self.is_hovered and self.bg_color:
            # Sáng hơn 10%
            current_bg = tuple(min(255, int(c * 1.1)) for c in self.bg_color)
            
        if current_bg:
            pygame.draw.rect(surface, current_bg, self.rect, border_radius=self.border_radius)
        if self.outline_color:
            pygame.draw.rect(surface, self.outline_color, self.rect, width=1, border_radius=self.border_radius)
            
        draw_text(surface, self.text, self.font, self.text_color, self.rect.centerx, self.rect.centery, "center")

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

# ==========================================
# 3. CORE ARCHITECTURE
# ==========================================
class ScreenManager:
    def __init__(self):
        self.screens = {}
        self.current_screen = None

    def add_screen(self, name, screen):
        self.screens[name] = screen

    def change_screen(self, name, **kwargs):
        self.current_screen = self.screens[name]
        self.current_screen.on_enter(**kwargs)

class BaseScreen:
    def __init__(self, manager):
        self.manager = manager
    def on_enter(self, **kwargs): pass
    def handle_event(self, event): pass
    def update(self): pass
    def draw(self, surface): pass

# ==========================================
# 4. CÁC MÀN HÌNH (SCREENS)
# ==========================================

class MenuScreen(BaseScreen):
    def __init__(self, manager):
        super().__init__(manager)
        self.selected_mode = "PVA"
        self.selected_diff = "MEDIUM"
        self.selected_algo = "alpha_beta"  # Mặc định Alpha-Beta
        self.selected_first = "HUMAN"      # Mặc định Người đi trước
        
        center_x = WIDTH // 2
        card_w = 400
        self.btn_start = Button(center_x - card_w//2, 650, card_w, 50, "BẮT ĐẦU", PRIMARY, BG_CARD, FONT_L, 14)
        
        # Define areas for clicks
        self.card_pvp = pygame.Rect(center_x - card_w//2, 300, card_w, 70)
        self.card_pva = pygame.Rect(center_x - card_w//2, 390, card_w, 230)
        
        # Chip độ khó
        self.chip_easy = pygame.Rect(center_x - card_w//2 + 90, 450, 60, 30)
        self.chip_medium = pygame.Rect(center_x - card_w//2 + 160, 450, 60, 30)
        self.chip_hard = pygame.Rect(center_x - card_w//2 + 230, 450, 60, 30)

        # Chip thuật toán
        self.chip_minimax = pygame.Rect(center_x - card_w//2 + 90, 510, 90, 30)
        self.chip_alphabeta = pygame.Rect(center_x - card_w//2 + 190, 510, 110, 30)
        
        # Chip đi trước
        self.chip_first_human = pygame.Rect(center_x - card_w//2 + 90, 570, 80, 30)
        self.chip_first_ai = pygame.Rect(center_x - card_w//2 + 180, 570, 80, 30)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.btn_start.check_hover(event.pos)
            
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.card_pvp.collidepoint(pos):
                self.selected_mode = "PVP"
            elif self.card_pva.collidepoint(pos):
                self.selected_mode = "PVA"
            
            if self.selected_mode == "PVA":
                if self.chip_easy.collidepoint(pos): self.selected_diff = "EASY"
                if self.chip_medium.collidepoint(pos): self.selected_diff = "MEDIUM"
                if self.chip_hard.collidepoint(pos): self.selected_diff = "HARD"
                # Chọn thuật toán
                if self.chip_minimax.collidepoint(pos): self.selected_algo = "minimax"
                if self.chip_alphabeta.collidepoint(pos): self.selected_algo = "alpha_beta"
                
                # Chọn đi trước
                if self.chip_first_human.collidepoint(pos): self.selected_first = "HUMAN"
                if self.chip_first_ai.collidepoint(pos): self.selected_first = "AI"
                
        if self.btn_start.is_clicked(event):
            self.manager.change_screen(
                "Game",
                mode=self.selected_mode,
                diff=self.selected_diff,
                algo=self.selected_algo,
                first=self.selected_first
            )

    def draw(self, surface):
        surface.fill(BG_MAIN)
        
        # 1. Header
        Icons.grid(surface, TEXT_MAIN, (30, 40), 24)
        draw_text(surface, "Caro AI", FONT_L, TEXT_MAIN, WIDTH//2, 40, "center")
        Icons.gear(surface, TEXT_MAIN, (WIDTH - 30, 40), 24)

        # 2. Hero Section
        hero_rect = pygame.Rect(WIDTH//2 - 40, 80, 80, 80)
        pygame.draw.rect(surface, BG_CARD, hero_rect, border_radius=20)
        Icons.gamepad(surface, PRIMARY, (WIDTH//2, 120), 40)
        draw_text(surface, "Chào mừng bạn!", FONT_XL, TEXT_MAIN, WIDTH//2, 190, "center")
        draw_text(surface, "Thử thách trí tuệ với trò chơi Cờ Caro đỉnh cao.", FONT_M, TEXT_MUTED, WIDTH//2, 220, "center")

        # 3. Chế độ chơi
        draw_text(surface, "Chế độ chơi", FONT_L, TEXT_MAIN, WIDTH//2 - 200, 270)
        
        # Card 1: PVP
        bg_pvp = ACCENT if self.selected_mode == "PVP" else BG_CARD
        pygame.draw.rect(surface, bg_pvp, self.card_pvp, border_radius=16)
        pygame.draw.circle(surface, BG_SURFACE if self.selected_mode != "PVP" else BG_CARD, (self.card_pvp.x + 30, 335), 18)
        Icons.people(surface, TEXT_MAIN, (self.card_pvp.x + 30, 335), 20)
        draw_text(surface, "Người vs Người", FONT_L, TEXT_MAIN, self.card_pvp.x + 60, 320)
        draw_text(surface, "Chơi cùng bạn bè trên cùng 1 máy", FONT_S, TEXT_MUTED if self.selected_mode != "PVP" else TEXT_MAIN, self.card_pvp.x + 60, 345)

        # Card 2: PVA
        bg_pva = ACCENT if self.selected_mode == "PVA" else BG_CARD
        pygame.draw.rect(surface, bg_pva, self.card_pva, border_radius=16)
        pygame.draw.circle(surface, BG_SURFACE if self.selected_mode != "PVA" else BG_CARD, (self.card_pva.x + 30, 425), 18)
        Icons.robot(surface, TEXT_MAIN, (self.card_pva.x + 30, 425), 20)
        draw_text(surface, "Người vs AI", FONT_L, TEXT_MAIN, self.card_pva.x + 60, 410)
        
        if self.selected_mode == "PVA":
            # Chips độ khó
            draw_text(surface, "ĐỘ KHÓ:", FONT_S, TEXT_MAIN, self.card_pva.x + 20, 465)
            for chip, name, code in [(self.chip_easy, "Dễ", "EASY"), (self.chip_medium, "Vừa", "MEDIUM"), (self.chip_hard, "Khó", "HARD")]:
                if self.selected_diff == code:
                    pygame.draw.rect(surface, PRIMARY, chip, border_radius=10)
                    draw_text(surface, name, FONT_M, BG_CARD, chip.centerx, chip.centery, "center")
                else:
                    pygame.draw.rect(surface, PRIMARY, chip, width=1, border_radius=10)
                    draw_text(surface, name, FONT_M, TEXT_MAIN, chip.centerx, chip.centery, "center")

            # Chips thuật toán
            draw_text(surface, "THUẬT TOÁN:", FONT_S, TEXT_MAIN, self.card_pva.x + 20, 525)
            for chip, name, code in [(self.chip_minimax, "Minimax", "minimax"), (self.chip_alphabeta, "Alpha-Beta", "alpha_beta")]:
                if self.selected_algo == code:
                    pygame.draw.rect(surface, O_COLOR, chip, border_radius=10)
                    draw_text(surface, name, FONT_M, BG_CARD, chip.centerx, chip.centery, "center")
                else:
                    pygame.draw.rect(surface, O_COLOR, chip, width=1, border_radius=10)
                    draw_text(surface, name, FONT_M, TEXT_MAIN, chip.centerx, chip.centery, "center")

            # Chips đi trước
            draw_text(surface, "ĐI TRƯỚC:", FONT_S, TEXT_MAIN, self.card_pva.x + 20, 585)
            for chip, name, code in [(self.chip_first_human, "Người", "HUMAN"), (self.chip_first_ai, "AI", "AI")]:
                if self.selected_first == code:
                    pygame.draw.rect(surface, X_COLOR if code == "HUMAN" else O_COLOR, chip, border_radius=10)
                    draw_text(surface, name, FONT_M, BG_CARD, chip.centerx, chip.centery, "center")
                else:
                    pygame.draw.rect(surface, X_COLOR if code == "HUMAN" else O_COLOR, chip, width=1, border_radius=10)
                    draw_text(surface, name, FONT_M, TEXT_MAIN, chip.centerx, chip.centery, "center")

        # 4. Nút Bắt đầu
        self.btn_start.draw(surface)

        # 5. Bottom Nav
        pygame.draw.rect(surface, BG_CARD, (0, HEIGHT - 70, WIDTH, 70))
        pygame.draw.line(surface, BG_SURFACE, (0, HEIGHT - 70), (WIDTH, HEIGHT - 70))
        Icons.gamepad(surface, PRIMARY, (WIDTH//2, HEIGHT - 45), 24, filled=True)
        draw_text(surface, "Play", FONT_L, PRIMARY, WIDTH//2, HEIGHT - 20, "center")
        pygame.draw.circle(surface, PRIMARY, (WIDTH//2, HEIGHT - 5), 3)

class GameScreen(BaseScreen):
    def __init__(self, manager):
        super().__init__(manager)
        self.board_size = 20
        self.board_pixel_size = 700
        self.cell_size = self.board_pixel_size // self.board_size
        self.board_rect = pygame.Rect(50, 50, self.cell_size * self.board_size, self.cell_size * self.board_size)
        
        sidebar_x = 800
        self.btn_undo = Button(sidebar_x, 600, 160, 45, "↩ Đánh lại", None, TEXT_MUTED, FONT_L, 12, TEXT_MUTED)
        self.btn_restart = Button(sidebar_x + 180, 600, 160, 45, "↺ Chơi mới", ACCENT, PRIMARY, FONT_L, 12)
        
        self.reset_game()

    def reset_game(self):
        self.logic_board = Board()
        self.turn = 1 # 1 is X, 2 is O
        self.last_move = None
        self.hovered_cell = None
        self.moves_count = 0
        self.start_time = time.time()
        self.is_game_over = False
        self.moves_history = []
        self.thinking = False

    def on_enter(self, **kwargs):
        self.mode = kwargs.get("mode", "PVA")
        self.diff = kwargs.get("diff", "MEDIUM")
        self.algo = kwargs.get("algo", "alpha_beta")
        self.first_player = kwargs.get("first", "HUMAN")
        
        self.human_player = 1 if self.first_player == "HUMAN" else 2
        self.ai_player = 2 if self.first_player == "HUMAN" else 1
        
        # Tạo AIPlayer với algorithm và depth được chọn từ menu
        depth_map = {"EASY": 2, "MEDIUM": 3, "HARD": 4}
        self.ai = AIPlayer(
            difficulty=self.diff,
            algorithm=self.algo,
            depth=depth_map.get(self.diff, 3),
        )
        
        self.reset_game()

    def check_win(self):
        term = self.logic_board.is_terminal()
        if term:
            self.is_game_over = True
            state, win = term
            if state == 'draw':
                winner_name = "Hòa"
            elif win == 1:
                if self.mode == "PVA":
                    winner_name = "Bạn" if self.first_player == "HUMAN" else "AI"
                else:
                    winner_name = "Người 1"
            else:
                if self.mode == "PVA":
                    winner_name = "AI" if self.first_player == "HUMAN" else "Bạn"
                else:
                    winner_name = "Người 2"
            
            elapsed = int(time.time() - self.start_time)
            mm, ss = elapsed // 60, elapsed % 60
            self.manager.change_screen("Result", winner=winner_name, moves=self.moves_count, time=f"{mm:02d}:{ss:02d}")

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            pos = event.pos
            self.btn_undo.check_hover(pos)
            self.btn_restart.check_hover(pos)
            
            if self.board_rect.collidepoint(pos):
                col = (pos[0] - self.board_rect.x) // self.cell_size
                row = (pos[1] - self.board_rect.y) // self.cell_size
                if 0 <= col < self.board_size and 0 <= row < self.board_size and self.logic_board.grid[row][col] == 0:
                    self.hovered_cell = (row, col)
                else:
                    self.hovered_cell = None
            else:
                self.hovered_cell = None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_undo.is_clicked(event):
                if not self.is_game_over and len(self.moves_history) >= (2 if self.mode == "PVA" else 1):
                    r, c = self.moves_history.pop()
                    self.logic_board.undo_move(r, c)
                    if self.mode == "PVA":
                        r, c = self.moves_history.pop()
                        self.logic_board.undo_move(r, c)
                    else:
                        self.turn = 3 - self.turn
                    self.last_move = self.moves_history[-1] if self.moves_history else None
                    self.moves_count = len(self.moves_history)
            
            if self.btn_restart.is_clicked(event):
                self.reset_game()

            if self.hovered_cell and not self.is_game_over and not self.thinking:
                if self.mode == "PVP" or (self.mode == "PVA" and self.turn == self.human_player):
                    r, c = self.hovered_cell
                    if self.logic_board.make_move(r, c, self.turn):
                        self.last_move = (r, c)
                        self.moves_history.append((r, c))
                        self.moves_count += 1
                        self.check_win()
                        if not self.is_game_over:
                            self.turn = 3 - self.turn # Switch turn
                            self.hovered_cell = None

    def update(self):
        if not self.is_game_over and self.mode == "PVA" and self.turn == self.ai_player and not self.thinking:
            self.thinking = True
            
            # Draw once to show "Đang suy nghĩ"
            self.draw(SCREEN)
            pygame.display.flip()
            
            ai_move = self.ai.get_best_move(self.logic_board, self.ai_player)
            if ai_move:
                r, c = ai_move
                self.logic_board.make_move(r, c, self.ai_player)
                self.last_move = (r, c)
                self.moves_history.append((r, c))
                self.moves_count += 1
                self.check_win()
                if not self.is_game_over:
                    self.turn = 3 - self.turn
            self.thinking = False

    def draw(self, surface):
        surface.fill(BG_MAIN)
        
        # 1. Header & Turn Indicator
        sidebar_x = 800
        Icons.grid(surface, TEXT_MAIN, (sidebar_x + 15, 30), 24)
        draw_text(surface, "Caro AI", FONT_L, TEXT_MAIN, sidebar_x + 170, 30, "center")
        Icons.gear(surface, TEXT_MAIN, (sidebar_x + 325, 30), 24)
        
        # Panel X
        p1_rect = pygame.Rect(sidebar_x, 80, 160, 50)
        pygame.draw.rect(surface, BG_CARD if self.turn == 1 else BG_MAIN, p1_rect, border_radius=12)
        if self.turn == 1: pygame.draw.rect(surface, ACCENT, p1_rect, width=2, border_radius=12)
        
        name_1 = "BẠN"
        if self.mode == "PVA":
            name_1 = "AI" if self.first_player == "AI" else "BẠN"
        else:
            name_1 = "NGƯỜI 1"
        draw_text(surface, name_1, FONT_S, TEXT_MUTED, p1_rect.x + 20, 90)
        draw_text(surface, "X", FONT_L, X_COLOR, p1_rect.x + 130, 105, "center")
        
        text_1 = "Lượt của X" if not (self.mode == "PVA" and self.turn == 1 and self.thinking) else "Đang suy nghĩ..."
        if self.turn == 1: draw_text(surface, text_1, FONT_M, TEXT_MAIN, p1_rect.x + 20, 105)
        
        # Panel O
        p2_rect = pygame.Rect(sidebar_x + 180, 80, 160, 50)
        pygame.draw.rect(surface, BG_CARD if self.turn == 2 else BG_MAIN, p2_rect, border_radius=12)
        if self.turn == 2: pygame.draw.rect(surface, ACCENT, p2_rect, width=2, border_radius=12)
        
        name_2 = "AI"
        if self.mode == "PVA":
            name_2 = "BẠN" if self.first_player == "AI" else "AI"
        else:
            name_2 = "NGƯỜI 2"
        draw_text(surface, name_2, FONT_S, TEXT_MUTED, p2_rect.x + 20, 90)
        draw_text(surface, "O", FONT_L, O_COLOR, p2_rect.x + 130, 105, "center")
        
        text_2 = "Lượt của O" if not (self.mode == "PVA" and self.turn == 2 and self.thinking) else "Đang suy nghĩ..."
        if self.turn == 2: draw_text(surface, text_2, FONT_M, TEXT_MAIN, p2_rect.x + 20, 105)

        # 2. Board
        pygame.draw.rect(surface, BG_CARD, self.board_rect, border_radius=16)
        
        # Vẽ lưới
        for i in range(1, self.board_size):
            pygame.draw.line(surface, BG_SURFACE, (self.board_rect.x, self.board_rect.y + i * self.cell_size), 
                             (self.board_rect.right, self.board_rect.y + i * self.cell_size))
            pygame.draw.line(surface, BG_SURFACE, (self.board_rect.x + i * self.cell_size, self.board_rect.y), 
                             (self.board_rect.x + i * self.cell_size, self.board_rect.bottom))

        # Vẽ quân cờ & Hover
        for r in range(self.board_size):
            for c in range(self.board_size):
                cx = self.board_rect.x + c * self.cell_size + self.cell_size // 2
                cy = self.board_rect.y + r * self.cell_size + self.cell_size // 2
                
                # Hover effect
                if self.hovered_cell == (r, c):
                    hover_rect = pygame.Rect(self.board_rect.x + c * self.cell_size, self.board_rect.y + r * self.cell_size, self.cell_size, self.cell_size)
                    pygame.draw.rect(surface, BG_SURFACE, hover_rect, border_radius=4)
                
                # Vẽ X / O
                val = self.logic_board.grid[r][c]
                if val == 1:
                    pygame.draw.circle(surface, BG_MAIN, (cx, cy), self.cell_size//2 - 2)
                    pygame.draw.circle(surface, X_COLOR, (cx, cy), self.cell_size//2 - 2, 2)
                    draw_text(surface, "×", FONT_L, X_COLOR, cx, cy-2, "center")
                elif val == 2:
                    pygame.draw.circle(surface, BG_MAIN, (cx, cy), self.cell_size//2 - 2)
                    pygame.draw.circle(surface, O_COLOR, (cx, cy), self.cell_size//2 - 2, 2)
                    draw_text(surface, "○", FONT_M, O_COLOR, cx, cy, "center")
                    
                # Last move highlight
                if self.last_move == (r, c):
                    hl_rect = pygame.Rect(self.board_rect.x + c * self.cell_size, self.board_rect.y + r * self.cell_size, self.cell_size, self.cell_size)
                    pygame.draw.rect(surface, PRIMARY, hl_rect, width=2, border_radius=4)

        # 3. AI Info Panel (chỉ hiện khi chơi với máy)
        if self.mode == "PVA":
            info_y = 150
            pygame.draw.rect(surface, BG_CARD, (sidebar_x, info_y, 340, 130), border_radius=12)
            pygame.draw.rect(surface, O_COLOR, (sidebar_x, info_y, 340, 130), width=1, border_radius=12)
            draw_text(surface, "Thông tin AI", FONT_L, O_COLOR, sidebar_x + 10, info_y + 8)
            draw_text(surface, f"Thuật toán: {self.ai.algorithm_display}", FONT_M, TEXT_MAIN, sidebar_x + 10, info_y + 32)
            draw_text(surface, f"Độ sâu: {self.ai.depth}", FONT_M, TEXT_MAIN, sidebar_x + 10, info_y + 52)
            # Hiện thông số nước đi cuối
            if self.ai.last_result:
                lr = self.ai.last_result
                draw_text(surface, f"Nodes: {lr['nodes_visited']}", FONT_M, TEXT_MUTED, sidebar_x + 10, info_y + 76)
                draw_text(surface, f"Score: {lr['score']}", FONT_M, TEXT_MUTED, sidebar_x + 170, info_y + 76)
                draw_text(surface, f"Time: {lr['execution_time']:.3f}s", FONT_M, TEXT_MUTED, sidebar_x + 10, info_y + 96)
            else:
                draw_text(surface, "Chưa có nước đi", FONT_S, TEXT_MUTED, sidebar_x + 10, info_y + 80)

        # 4. Time Bar
        time_y = 300 if self.mode == "PVA" else 150
        draw_text(surface, "Thời gian", FONT_M, TEXT_MAIN, sidebar_x, time_y)
        
        elapsed = int(time.time() - self.start_time) if not self.is_game_over else 0
        mm, ss = elapsed // 60, elapsed % 60
        draw_text(surface, f"{mm:02d}:{ss:02d}", FONT_L, PRIMARY, sidebar_x + 340, time_y + 10, "right")
        pygame.draw.rect(surface, BG_SURFACE, (sidebar_x, time_y + 30, 340, 8), border_radius=4)
        progress = min((elapsed % 60) / 60.0, 1.0)
        fill_width = 340 * progress
        if fill_width > 0:
            pygame.draw.rect(surface, ACCENT, (sidebar_x, time_y + 30, fill_width, 8), border_radius=4)

        # 5. Buttons
        self.btn_undo.draw(surface)
        self.btn_restart.draw(surface)


class ResultScreen(BaseScreen):
    def __init__(self, manager):
        super().__init__(manager)
        center_x = WIDTH // 2
        card_w = 400
        self.btn_replay = Button(center_x - card_w//2, 500, card_w, 50, "↺ Chơi lại", ACCENT, PRIMARY, FONT_L, 14)
        self.btn_menu = Button(center_x - card_w//2, 570, card_w, 50, "Về Menu", None, TEXT_MUTED, FONT_L, 14, TEXT_MUTED)
        self.winner = ""
        self.moves = 0
        self.time_str = ""

    def on_enter(self, **kwargs):
        self.winner = kwargs.get("winner", "Hòa")
        self.moves = kwargs.get("moves", 0)
        self.time_str = kwargs.get("time", "00:00")

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.btn_replay.check_hover(event.pos)
            self.btn_menu.check_hover(event.pos)
            
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_replay.is_clicked(event):
                self.manager.change_screen("Game")
            if self.btn_menu.is_clicked(event):
                self.manager.change_screen("Menu")

    def draw(self, surface):
        surface.fill(BG_MAIN)
        
        # 1. Trophy
        pygame.draw.circle(surface, ACCENT, (WIDTH//2, 180), 50)
        Icons.trophy(surface, BG_CARD, (WIDTH//2, 180), 50)

        # 2. Title
        if self.winner == "Bạn" or self.winner == "Người 1":
            title = f"{self.winner} thắng! 🎉"
            sub = "Chiến thuật tuyệt vời!"
        elif self.winner == "AI" or self.winner == "Người 2":
            title = f"{self.winner} thắng!"
            sub = "Chúc bạn may mắn lần sau."
        else:
            title = "Hòa rồi!"
            sub = "Một trận đấu ngang tài ngang sức."
            
        draw_text(surface, title, FONT_XXL, TEXT_MAIN, WIDTH//2, 270, "center")
        draw_text(surface, sub, FONT_M, TEXT_MUTED, WIDTH//2, 310, "center")

        # 3. Stats Cards
        card_y = 360
        center_x = WIDTH // 2
        
        # Card 1
        pygame.draw.rect(surface, BG_SURFACE, (center_x - 160, card_y, 150, 80), border_radius=12)
        draw_text(surface, "Số nước đi", FONT_M, TEXT_MUTED, center_x - 85, card_y + 25, "center")
        draw_text(surface, str(self.moves), FONT_XL, TEXT_MAIN, center_x - 85, card_y + 55, "center")
        
        # Card 2
        pygame.draw.rect(surface, BG_SURFACE, (center_x + 10, card_y, 150, 80), border_radius=12)
        draw_text(surface, "Thời gian", FONT_M, TEXT_MUTED, center_x + 85, card_y + 25, "center")
        draw_text(surface, self.time_str, FONT_XL, TEXT_MAIN, center_x + 85, card_y + 55, "center")

        # 4. Buttons
        self.btn_replay.draw(surface)
        self.btn_menu.draw(surface)


# ==========================================
# 5. MAIN LOOP
# ==========================================
def main():
    manager = ScreenManager()
    manager.add_screen("Menu", MenuScreen(manager))
    manager.add_screen("Game", GameScreen(manager))
    manager.add_screen("Result", ResultScreen(manager))
    
    manager.change_screen("Menu")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            manager.current_screen.handle_event(event)

        manager.current_screen.update()
        manager.current_screen.draw(SCREEN)
        
        pygame.display.flip()
        CLOCK.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
