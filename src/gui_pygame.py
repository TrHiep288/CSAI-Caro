import pygame
import sys
import time
import math
import ctypes
from src.board import Board
from src.ai import AIPlayer

try:
    if sys.platform == "win32":
        ctypes.windll.user32.SetProcessDPIAware()
except Exception:
    pass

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
X_COLOR      = (58, 111, 204)   # Quân X màu XANH
O_COLOR      = (214, 75, 75)    # Quân O màu ĐỎ
ACTIVE_CHIP  = (200, 168, 75)
BORDER       = (220, 210, 185)


pygame.init()
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Caro AI - Warm Cream")
CLOCK = pygame.time.Clock()

# Load piece assets
import os as _os
# __file__ = .../src/gui_pygame.py -> dirname = .../src -> dirname = project root
_SRC_DIR    = _os.path.dirname(_os.path.abspath(__file__))
_ASSETS_DIR = _os.path.join(_os.path.dirname(_SRC_DIR), "assets")
# Fallback: neu chay tu thu muc goc, dung CWD
if not _os.path.isdir(_ASSETS_DIR):
    _ASSETS_DIR = _os.path.join(_os.getcwd(), "assets")


def _load_piece(filename):
    path = _os.path.join(_ASSETS_DIR, filename)
    try:
        img = pygame.image.load(path).convert_alpha()
        return img
    except Exception:
        return None

_RAW_X       = _load_piece("X_caro.png")
_RAW_O       = _load_piece("O_caro.png")
_RAW_CUP     = _load_piece("cup.jpg")
_RAW_AI      = _load_piece("AI.jpg")
_RAW_AVTGAME = _load_piece("avtgame.png")
_RAW_PVP     = _load_piece("pvp.jpg")
_PIECE_CACHE: dict = {}  # key: (piece, size) -> scaled Surface

def get_piece_surf(piece: int, size: int):
    """Return cached scaled surface for piece (1=X, 2=O) at given pixel size."""
    key = (piece, size)
    if key not in _PIECE_CACHE:
        raw = _RAW_X if piece == 1 else _RAW_O
        if raw:
            _PIECE_CACHE[key] = pygame.transform.smoothscale(raw, (size, size))
        else:
            _PIECE_CACHE[key] = None
    return _PIECE_CACHE[key]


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

def draw_shadow(sf, rect, radius, offset=(0, 4), color=(0, 0, 0, 30)):
    s = pygame.Surface((rect.w + abs(offset[0]) + 8, rect.h + abs(offset[1]) + 8), pygame.SRCALPHA)
    sr = pygame.Rect(4, 4, rect.w, rect.h)
    pygame.draw.rect(s, color, sr, border_radius=radius)
    sf.blit(s, (rect.x + offset[0] - 4, rect.y + offset[1] - 4))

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
        y_off = -2 if self.is_hovered else 0
        draw_r = self.rect.copy()
        draw_r.y += y_off
        current_bg = self.bg_color
        if self.is_hovered and self.bg_color:
            current_bg = tuple(min(255, int(c * 1.12)) for c in self.bg_color)
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
        shadow_offset = (0, 6) if self.is_hovered else (0, 3)
        if current_bg:
            draw_shadow(surface, draw_r, self.border_radius, offset=shadow_offset, color=(0,0,0,25))
            pygame.draw.rect(surface, current_bg, draw_r, border_radius=self.border_radius)
        if self.outline_color:
            pygame.draw.rect(surface, self.outline_color, draw_r, width=1, border_radius=self.border_radius)
        draw_text(surface, self.text, self.font, self.text_color, draw_r.centerx, draw_r.centery, "center")

    def check_hover(self, pos):
        prev = self.is_hovered
        self.is_hovered = self.rect.collidepoint(pos)
        if not self.is_hovered and prev:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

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
        start_x = center_x - card_w//2 + 130
        self.chip_easy = pygame.Rect(start_x, 450, 60, 30)
        self.chip_medium = pygame.Rect(start_x + 70, 450, 60, 30)
        self.chip_hard = pygame.Rect(start_x + 140, 450, 60, 30)

        # Chip thuật toán
        self.chip_minimax = pygame.Rect(start_x, 510, 90, 30)
        self.chip_alphabeta = pygame.Rect(start_x + 100, 510, 110, 30)
        
        # Chip đi trước
        self.chip_first_human = pygame.Rect(start_x, 570, 80, 30)
        self.chip_first_ai = pygame.Rect(start_x + 90, 570, 80, 30)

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

        # 2. Hero Section — dung anh AI.jpg
        # 2. Hero Section - dung avtgame.png
        hero_size = 90
        hero_x = WIDTH // 2 - hero_size // 2
        hero_y = 75
        raw_hero = _RAW_AVTGAME
        if raw_hero:
            hero_surf = pygame.transform.smoothscale(raw_hero, (hero_size, hero_size))
            mask = pygame.Surface((hero_size, hero_size), pygame.SRCALPHA)
            pygame.draw.circle(mask, (255,255,255,255), (hero_size//2, hero_size//2), hero_size//2)
            hero_surf.blit(mask, (0,0), special_flags=pygame.BLEND_RGBA_MIN)
            draw_shadow(surface, pygame.Rect(hero_x, hero_y, hero_size, hero_size), hero_size//2, offset=(0,5), color=(0,0,0,25))
            surface.blit(hero_surf, (hero_x, hero_y))
            pygame.draw.circle(surface, ACCENT, (WIDTH//2, hero_y + hero_size//2), hero_size//2 + 2, 2)
        else:
            pygame.draw.rect(surface, BG_CARD, pygame.Rect(WIDTH//2-40, hero_y, 80, 80), border_radius=20)
            Icons.gamepad(surface, PRIMARY, (WIDTH//2, hero_y+40), 40)
        draw_text(surface, "Chào mừng bạn!", FONT_XL, TEXT_MAIN, WIDTH//2, 190, "center")
        draw_text(surface, "Thử thách trí tuệ với trò chơi Cờ Caro đỉnh cao.", FONT_M, TEXT_MUTED, WIDTH//2, 220, "center")

        # 3. Chế độ chơi
        draw_text(surface, "Chế độ chơi", FONT_L, TEXT_MAIN, WIDTH//2 - 200, 270)
        
        # Card 1: PVP
        bg_pvp = ACCENT if self.selected_mode == "PVP" else BG_CARD
        pygame.draw.rect(surface, bg_pvp, self.card_pvp, border_radius=16)
        pvp_th = 36
        pvp_th_x = self.card_pvp.x + 10
        pvp_th_y = 317
        if _RAW_PVP:
            pvp_thumb = pygame.transform.smoothscale(_RAW_PVP, (pvp_th, pvp_th))
            mask3 = pygame.Surface((pvp_th, pvp_th), pygame.SRCALPHA)
            pygame.draw.circle(mask3, (255,255,255,255), (pvp_th//2, pvp_th//2), pvp_th//2)
            pvp_thumb.blit(mask3, (0,0), special_flags=pygame.BLEND_RGBA_MIN)
            surface.blit(pvp_thumb, (pvp_th_x, pvp_th_y))
            pygame.draw.circle(surface, ACCENT if self.selected_mode=="PVP" else BORDER, (pvp_th_x+pvp_th//2, pvp_th_y+pvp_th//2), pvp_th//2+1, 1)
        else:
            pygame.draw.circle(surface, BG_SURFACE if self.selected_mode != "PVP" else BG_CARD, (self.card_pvp.x + 30, 335), 18)
            Icons.people(surface, TEXT_MAIN, (self.card_pvp.x + 30, 335), 20)
        draw_text(surface, "Người vs Người", FONT_L, TEXT_MAIN, self.card_pvp.x + 55, 320)
        draw_text(surface, "Chơi cùng bạn bè trên cùng 1 máy", FONT_S, TEXT_MUTED if self.selected_mode != "PVP" else TEXT_MAIN, self.card_pvp.x + 55, 345)

        # Card 2: PVA
        bg_pva = ACCENT if self.selected_mode == "PVA" else BG_CARD
        pygame.draw.rect(surface, bg_pva, self.card_pva, border_radius=16)
        # Thumbnail AI.jpg tron trong card
        ai_th = 36
        ai_th_x = self.card_pva.x + 10
        ai_th_y = 407
        if _RAW_AI:
            ai_thumb = pygame.transform.smoothscale(_RAW_AI, (ai_th, ai_th))
            mask2 = pygame.Surface((ai_th, ai_th), pygame.SRCALPHA)
            pygame.draw.circle(mask2, (255,255,255,255), (ai_th//2, ai_th//2), ai_th//2)
            ai_thumb.blit(mask2, (0,0), special_flags=pygame.BLEND_RGBA_MIN)
            surface.blit(ai_thumb, (ai_th_x, ai_th_y))
            pygame.draw.circle(surface, ACCENT if self.selected_mode=="PVA" else BORDER, (ai_th_x+ai_th//2, ai_th_y+ai_th//2), ai_th//2+1, 1)
        else:
            pygame.draw.circle(surface, BG_SURFACE if self.selected_mode != "PVA" else BG_CARD, (self.card_pva.x + 30, 425), 18)
            Icons.robot(surface, TEXT_MAIN, (self.card_pva.x + 30, 425), 20)
        draw_text(surface, "Người vs AI", FONT_L, TEXT_MAIN, self.card_pva.x + 55, 410)
        
        if self.selected_mode == "PVA":
            # Chips độ khó
            draw_text(surface, "ĐỘ KHÓ:", FONT_S, TEXT_MAIN, self.card_pva.x + 115, 465, "right")
            for chip, name, code in [(self.chip_easy, "Dễ", "EASY"), (self.chip_medium, "Vừa", "MEDIUM"), (self.chip_hard, "Khó", "HARD")]:
                if self.selected_diff == code:
                    pygame.draw.rect(surface, PRIMARY, chip, border_radius=10)
                    draw_text(surface, name, FONT_M, BG_CARD, chip.centerx, chip.centery, "center")
                else:
                    pygame.draw.rect(surface, PRIMARY, chip, width=1, border_radius=10)
                    draw_text(surface, name, FONT_M, TEXT_MAIN, chip.centerx, chip.centery, "center")

            # Chips thuat toan
            draw_text(surface, "THUẬT TOÁN:", FONT_S, TEXT_MAIN, self.card_pva.x + 115, 525, "right")
            for chip, name, code in [(self.chip_minimax, "Minimax", "minimax"), (self.chip_alphabeta, "Alpha-Beta", "alpha_beta")]:
                if self.selected_algo == code:
                    pygame.draw.rect(surface, PRIMARY, chip, border_radius=10)
                    draw_text(surface, name, FONT_M, BG_CARD, chip.centerx, chip.centery, "center")
                else:
                    pygame.draw.rect(surface, PRIMARY, chip, width=1, border_radius=10)
                    draw_text(surface, name, FONT_M, TEXT_MAIN, chip.centerx, chip.centery, "center")

            # Chips di truoc
            draw_text(surface, "ĐI TRƯỚC:", FONT_S, TEXT_MAIN, self.card_pva.x + 115, 585, "right")
            for chip, name, code in [(self.chip_first_human, "Người", "HUMAN"), (self.chip_first_ai, "AI", "AI")]:
                if self.selected_first == code:
                    pygame.draw.rect(surface, PRIMARY, chip, border_radius=10)
                    draw_text(surface, name, FONT_M, BG_CARD, chip.centerx, chip.centery, "center")
                else:
                    pygame.draw.rect(surface, PRIMARY, chip, width=1, border_radius=10)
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
        self.btn_undo        = Button(sidebar_x,       600, 160, 45, "Đánh lại",   None,    TEXT_MUTED, FONT_L, 12, TEXT_MUTED)
        self.btn_restart     = Button(sidebar_x + 180, 600, 160, 45, "Chơi mới",   ACCENT,  PRIMARY,    FONT_L, 12)
        self.btn_pause       = Button(sidebar_x,       655, 100, 38, "Tạm dừng",   BG_CARD, TEXT_MAIN,  FONT_M, 10, BORDER)
        self.btn_change_mode = Button(sidebar_x + 115, 655, 115, 38, "Đổi chế Độ", BG_CARD, TEXT_MAIN,  FONT_M, 10, BORDER)
        self.btn_quit        = Button(sidebar_x + 245, 655, 95,  38, "Thoát",      (210,80,80), BG_CARD, FONT_M, 10)

        self.reset_game()

    def reset_game(self):
        self.logic_board = Board()
        self.turn = 1
        self.last_move = None
        self.hovered_cell = None
        self.moves_count = 0
        self.start_time = time.time()
        self.is_game_over = False
        self.moves_history = []
        self.thinking = False
        self.is_paused = False
        self.paused_elapsed = 0   # tong thoi gian da dung
        self.pause_start = None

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
            self.manager.change_screen(
                "Result", 
                winner=winner_name, 
                moves=self.moves_count, 
                time=f"{mm:02d}:{ss:02d}",
                mode=self.mode,
                diff=self.diff,
                algo=self.algo,
                first=self.first_player
            )

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            pos = event.pos
            self.btn_undo.check_hover(pos)
            self.btn_restart.check_hover(pos)
            self.btn_pause.check_hover(pos)
            self.btn_change_mode.check_hover(pos)
            self.btn_quit.check_hover(pos)

            if not self.is_paused and self.board_rect.collidepoint(pos):
                col = (pos[0] - self.board_rect.x) // self.cell_size
                row = (pos[1] - self.board_rect.y) // self.cell_size
                if 0 <= col < self.board_size and 0 <= row < self.board_size and self.logic_board.grid[row][col] == 0:
                    self.hovered_cell = (row, col)
                else:
                    self.hovered_cell = None
            else:
                self.hovered_cell = None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Pause / Resume
            if self.btn_pause.is_clicked(event):
                if not self.is_game_over:
                    if self.is_paused:
                        # Resume: bo sung thoi gian pause vao paused_elapsed
                        self.paused_elapsed += time.time() - self.pause_start
                        self.pause_start = None
                        self.is_paused = False
                    else:
                        self.pause_start = time.time()
                        self.is_paused = True

            # Doi che do -> ve Menu
            if self.btn_change_mode.is_clicked(event):
                self.manager.change_screen("Menu")

            # Thoat
            if self.btn_quit.is_clicked(event):
                pygame.quit()
                sys.exit()

            if not self.is_paused:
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
                                self.turn = 3 - self.turn
                                self.hovered_cell = None

    def update(self):
        if self.is_paused or self.is_game_over:
            return
            
        # NẾU ĐẾN LƯỢT AI VÀ CHƯA BẮT ĐẦU TÍNH TOÁN
        if self.mode == "PVA" and self.turn == self.ai_player and not self.thinking:
            self.thinking = True
            self._ai_thread_done = False
            self._ai_move_result = None
            
            import threading
            def ai_worker():
                # Tạo bản sao của bàn cờ để AI tính toán không làm nhấp nháy giao diện
                board_copy = self.logic_board.copy()
                self._ai_move_result = self.ai.get_best_move(board_copy, self.ai_player)
                self._ai_thread_done = True
                
            # Chạy AI ở một luồng riêng (Thread) để không block giao diện Pygame
            threading.Thread(target=ai_worker, daemon=True).start()

        # NẾU AI ĐANG TÍNH TOÁN VÀ LUỒNG ĐÃ XONG
        elif self.mode == "PVA" and self.turn == self.ai_player and self.thinking and getattr(self, '_ai_thread_done', False):
            ai_move = self._ai_move_result
            if ai_move:
                r, c = ai_move
                # In output máy đi với thống kê
                if self.ai.last_result:
                    score = self.ai.last_result.get('score', '?')
                    nodes = self.ai.last_result.get('nodes_visited', '?')
                    exec_time = self.ai.last_result.get('execution_time', '?')
                    print(f"AI chose: ({r}, {c}) | Score: {score} | Nodes: {nodes} | Time: {exec_time}s")
                self.logic_board.make_move(r, c, self.ai_player)
                self.last_move = (r, c)
                self.moves_history.append((r, c))
                self.moves_count += 1
                self.check_win()
                if not self.is_game_over:
                    self.turn = 3 - self.turn
            self.thinking = False
            self._ai_thread_done = False

    def draw(self, surface):
        surface.fill(BG_MAIN)
        
        # 1. Header & Turn Indicator
        sidebar_x = 800
        Icons.grid(surface, TEXT_MAIN, (sidebar_x + 15, 30), 24)
        draw_text(surface, "Caro AI", FONT_L, TEXT_MAIN, sidebar_x + 170, 30, "center")
        Icons.gear(surface, TEXT_MAIN, (sidebar_x + 325, 30), 24)
        
        # Panel X (Player 1)
        p1_rect = pygame.Rect(sidebar_x, 55, 165, 70)
        is_p1_active = self.turn == 1
        p1_bg = BG_CARD
        pygame.draw.rect(surface, p1_bg, p1_rect, border_radius=14)
        if is_p1_active:
            draw_shadow(surface, p1_rect, 14, offset=(0,3), color=(200,168,75,40))
            pygame.draw.rect(surface, ACCENT, p1_rect, width=2, border_radius=14)

        # Icon X tu asset
        icon_sz = 36
        x_surf = get_piece_surf(1, icon_sz)
        if x_surf:
            surface.blit(x_surf, (p1_rect.x + 10, p1_rect.y + (p1_rect.h - icon_sz)//2))
        else:
            draw_text(surface, "X", FONT_L, X_COLOR, p1_rect.x + 28, p1_rect.centery, "center")

        name_1 = ("AI" if self.first_player == "AI" else "BAN") if self.mode == "PVA" else "NGƯỜI 1"
        draw_text(surface, name_1, FONT_S, TEXT_MUTED, p1_rect.x + 54, p1_rect.y + 14)
        if is_p1_active:
            thinking_1 = self.mode == "PVA" and self.turn == 1 and self.thinking
            status_1 = "Đang suy nghĩ..." if thinking_1 else "Lượt của X"
            draw_text(surface, status_1, FONT_M, PRIMARY if not thinking_1 else O_COLOR, p1_rect.x + 54, p1_rect.y + 38)
        else:
            draw_text(surface, "Chờ...", FONT_M, TEXT_MUTED, p1_rect.x + 54, p1_rect.y + 38)

        # Panel O (Player 2)
        p2_rect = pygame.Rect(sidebar_x + 175, 55, 165, 70)
        is_p2_active = self.turn == 2
        pygame.draw.rect(surface, BG_CARD, p2_rect, border_radius=14)
        if is_p2_active:
            draw_shadow(surface, p2_rect, 14, offset=(0,3), color=(200,168,75,40))
            pygame.draw.rect(surface, ACCENT, p2_rect, width=2, border_radius=14)

        # Icon O tu asset
        o_surf = get_piece_surf(2, icon_sz)
        if o_surf:
            surface.blit(o_surf, (p2_rect.x + 10, p2_rect.y + (p2_rect.h - icon_sz)//2))
        else:
            draw_text(surface, "O", FONT_L, O_COLOR, p2_rect.x + 28, p2_rect.centery, "center")

        name_2 = ("BAN" if self.first_player == "AI" else "AI") if self.mode == "PVA" else "NGƯỜI 2"
        draw_text(surface, name_2, FONT_S, TEXT_MUTED, p2_rect.x + 54, p2_rect.y + 14)
        if is_p2_active:
            thinking_2 = self.mode == "PVA" and self.turn == 2 and self.thinking
            status_2 = "Đang suy nghĩ..." if thinking_2 else "Lượt của O"
            draw_text(surface, status_2, FONT_M, PRIMARY if not thinking_2 else X_COLOR, p2_rect.x + 54, p2_rect.y + 38)
        else:
            draw_text(surface, "Chờ...", FONT_M, TEXT_MUTED, p2_rect.x + 54, p2_rect.y + 38)


        # 2. Board
        draw_shadow(surface, self.board_rect, 16, offset=(0, 6), color=(0,0,0,18))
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

                # Ve X / O tu file assets
                val = self.logic_board.grid[r][c]
                if val in (1, 2):
                    cs = self.cell_size
                    pad = max(4, cs // 8)
                    piece_size = cs - pad * 2
                    surf = get_piece_surf(val, piece_size)
                    if surf:
                        surface.blit(surf, (cx - piece_size // 2, cy - piece_size // 2))
                    else:
                        # Fallback: ve tay neu load asset that bai
                        if val == 1:
                            th = max(3, cs // 8) * 3; big = piece_size * 3
                            tmp = pygame.Surface((big, big), pygame.SRCALPHA)
                            pygame.draw.line(tmp, X_COLOR, (th//2, th//2), (big-th//2, big-th//2), th)
                            pygame.draw.line(tmp, X_COLOR, (th//2, big-th//2), (big-th//2, th//2), th)
                            surface.blit(pygame.transform.smoothscale(tmp, (piece_size, piece_size)), (cx - piece_size//2, cy - piece_size//2))
                        else:
                            th = max(3, cs // 8) * 3; big = piece_size * 3
                            tmp = pygame.Surface((big, big), pygame.SRCALPHA)
                            pygame.draw.circle(tmp, O_COLOR, (big//2, big//2), big//2 - th, th)
                            surface.blit(pygame.transform.smoothscale(tmp, (piece_size, piece_size)), (cx - piece_size//2, cy - piece_size//2))


                # Last move highlight
                if self.last_move == (r, c):
                    hl_rect = pygame.Rect(self.board_rect.x + c * self.cell_size, self.board_rect.y + r * self.cell_size, self.cell_size, self.cell_size)
                    pygame.draw.rect(surface, ACCENT, hl_rect, width=2, border_radius=4)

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
                draw_text(surface, f"Time: {lr['execution_time']:.3f}s", FONT_M, TEXT_MUTED, sidebar_x + 170, info_y + 76)
            else:
                draw_text(surface, "Chưa có nước đi", FONT_S, TEXT_MUTED, sidebar_x + 10, info_y + 80)

        # 4. Time Bar
        time_y = 300 if self.mode == "PVA" else 150
        draw_text(surface, "Thời gian", FONT_M, TEXT_MAIN, sidebar_x, time_y)

        # Tinh thoi gian chuan (tru khoang da pause)
        if not self.is_game_over:
            paused_total = self.paused_elapsed
            if self.is_paused and self.pause_start:
                paused_total += time.time() - self.pause_start
            elapsed = int(time.time() - self.start_time - paused_total)
        else:
            elapsed = 0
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

        # Label tren btn_pause phu thuoc trang thai
        self.btn_pause.text = "Tiếp tục" if self.is_paused else "Tạm dừng"
        self.btn_pause.bg_color = ACCENT if self.is_paused else BG_CARD
        self.btn_pause.text_color = PRIMARY if self.is_paused else TEXT_MAIN
        self.btn_pause.draw(surface)
        self.btn_change_mode.draw(surface)
        self.btn_quit.draw(surface)

        # 6. Pause overlay
        if self.is_paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 110))
            surface.blit(overlay, (0, 0))
            box = pygame.Rect(WIDTH//2 - 160, HEIGHT//2 - 70, 320, 140)
            draw_shadow(surface, box, 20, offset=(0, 8), color=(0, 0, 0, 60))
            pygame.draw.rect(surface, BG_CARD, box, border_radius=20)
            draw_text(surface, "Tạm dừng", FONT_XL, TEXT_MAIN, WIDTH//2, HEIGHT//2 - 30, "center")
            draw_text(surface, "Nhấn 'Tiếp tục' để chơi lại", FONT_M, TEXT_MUTED, WIDTH//2, HEIGHT//2 + 15, "center")


class ResultScreen(BaseScreen):
    def __init__(self, manager):
        super().__init__(manager)
        center_x = WIDTH // 2
        card_w = 400
        self.btn_replay = Button(center_x - card_w//2, 500, card_w, 50, "Chơi lại", ACCENT, PRIMARY, FONT_L, 14)
        self.btn_menu = Button(center_x - card_w//2, 570, card_w, 50, "Về Menu", None, TEXT_MUTED, FONT_L, 14, TEXT_MUTED)
        self.winner = ""
        self.moves = 0
        self.time_str = ""

    def on_enter(self, **kwargs):
        self.winner = kwargs.get("winner", "Hòa")
        self.moves = kwargs.get("moves", 0)
        self.time_str = kwargs.get("time", "00:00")
        # Lưu lại cài đặt trận đấu để khi bấm "Chơi lại" không bị mất
        self.game_params = {
            "mode": kwargs.get("mode"),
            "diff": kwargs.get("diff"),
            "algo": kwargs.get("algo"),
            "first": kwargs.get("first")
        }

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.btn_replay.check_hover(event.pos)
            self.btn_menu.check_hover(event.pos)
            
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_replay.is_clicked(event):
                self.manager.change_screen("Game", **self.game_params)
            if self.btn_menu.is_clicked(event):
                self.manager.change_screen("Menu")

    def draw(self, surface):
        surface.fill(BG_MAIN)
        
        # 1. Trophy (dung anh cup.png)
        cup_size = 130
        cup_x = WIDTH // 2 - cup_size // 2
        cup_y = 100
        if _RAW_CUP:
            cup_surf = pygame.transform.smoothscale(_RAW_CUP, (cup_size, cup_size))
            cup_rect = pygame.Rect(cup_x, cup_y, cup_size, cup_size)
            draw_shadow(surface, cup_rect, 20, offset=(0, 8), color=(0, 0, 0, 30))
            surface.blit(cup_surf, (cup_x, cup_y))
        else:
            pygame.draw.circle(surface, ACCENT, (WIDTH//2, 155), 55)
            pygame.draw.circle(surface, BG_CARD, (WIDTH//2, 155), 35)

        # 2. Title
        if self.winner == "Bạn" or self.winner == "Người 1":
            title = f"{self.winner} thắng!"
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
