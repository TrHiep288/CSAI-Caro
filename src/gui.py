import pygame
import sys
import time

try:
    from src.ai import AIPlayer
except ImportError:
    # Dummy placeholder in case ai is not properly set up
    class AIPlayer:
        def __init__(self, depth):
            self.depth = depth
        def get_best_move(self, board, player):
            import random
            moves = board.get_valid_moves()
            if moves:
                return random.choice(moves)
            return None

# Cài đặt thông số
BOARD_SIZE = 9
CELL_SIZE = 60
MARGIN = 40
WINDOW_W = CELL_SIZE * BOARD_SIZE + MARGIN * 2
WINDOW_H = CELL_SIZE * BOARD_SIZE + MARGIN * 2 + 80

# Màu sắc
BG_COLOR      = (245, 210, 140)
LINE_COLOR    = (80, 50, 20)
X_COLOR       = (220, 50, 50)
O_COLOR       = (30, 80, 200)
HIGHLIGHT     = (255, 255, 0, 120)
TEXT_COLOR    = (30, 30, 30)
BTN_COLOR     = (100, 160, 100)
BTN_HOVER     = (130, 200, 130)

class CaroGUI:
    def __init__(self, board, game_mode='PvAI', ai_depth=3):
        self.board = board
        self.game_mode = game_mode
        self.ai_depth = ai_depth
        
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption(f"Cờ Caro - {self.game_mode}")
        
        pygame.font.init()
        # Fallback fonts
        self.font_board = pygame.font.SysFont("arial", 20)
        self.font_info = pygame.font.SysFont("segoeui", 26)
        self.font_btn = pygame.font.SysFont("segoeui", 22, bold=True)
        self.font_piece = pygame.font.SysFont("segoeui", 40, bold=True)
        self.font_popup = pygame.font.SysFont("segoeui", 40, bold=True)
        
        self.current_player = 1 # 1: X, 2: O
        self.last_move = None
        self.is_game_over = False
        self.winner = None
        self.thinking = False
        
        if self.game_mode == 'PvAI':
            self.ai = AIPlayer(depth=self.ai_depth)
            
    def draw_board(self):
        self.screen.fill(BG_COLOR)
        
        # Vẽ lưới
        for i in range(BOARD_SIZE):
            # Cột
            start_pos_v = (MARGIN + i * CELL_SIZE + CELL_SIZE//2, MARGIN + CELL_SIZE//2)
            end_pos_v = (MARGIN + i * CELL_SIZE + CELL_SIZE//2, MARGIN + (BOARD_SIZE - 1) * CELL_SIZE + CELL_SIZE//2)
            pygame.draw.line(self.screen, LINE_COLOR, start_pos_v, end_pos_v, 2)
            
            # Hàng
            start_pos_h = (MARGIN + CELL_SIZE//2, MARGIN + i * CELL_SIZE + CELL_SIZE//2)
            end_pos_h = (MARGIN + (BOARD_SIZE - 1) * CELL_SIZE + CELL_SIZE//2, MARGIN + i * CELL_SIZE + CELL_SIZE//2)
            pygame.draw.line(self.screen, LINE_COLOR, start_pos_h, end_pos_h, 2)
            
            # Vẽ số hàng / cột
            col_text = self.font_board.render(str(i), True, LINE_COLOR)
            self.screen.blit(col_text, (MARGIN + i * CELL_SIZE + CELL_SIZE//2 - col_text.get_width()//2, MARGIN//4))
            
            row_text = self.font_board.render(str(i), True, LINE_COLOR)
            self.screen.blit(row_text, (MARGIN//4, MARGIN + i * CELL_SIZE + CELL_SIZE//2 - row_text.get_height()//2))

        # Điểm sao (sao vị trí chuẩn cho bàn 9x9 thường ở giữa và 4 góc phần tư)
        stars = [(2,2), (2,6), (4,4), (6,2), (6,6)]
        for r, c in stars:
            center = (MARGIN + c * CELL_SIZE + CELL_SIZE//2, MARGIN + r * CELL_SIZE + CELL_SIZE//2)
            pygame.draw.circle(self.screen, LINE_COLOR, center, 5)

    def draw_pieces(self):
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                player = self.board.grid[r][c]
                center = (MARGIN + c * CELL_SIZE + CELL_SIZE//2, MARGIN + r * CELL_SIZE + CELL_SIZE//2)
                
                # Highlight ô cuối cùng
                if self.last_move == (r, c):
                    highlight_surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                    highlight_surf.fill(HIGHLIGHT)
                    self.screen.blit(highlight_surf, (MARGIN + c * CELL_SIZE, MARGIN + r * CELL_SIZE))
                
                if player == 1:
                    pygame.draw.circle(self.screen, X_COLOR, center, CELL_SIZE//2 - 5, 3)
                    text = self.font_piece.render("X", True, X_COLOR)
                    self.screen.blit(text, text.get_rect(center=center))
                elif player == 2:
                    pygame.draw.circle(self.screen, O_COLOR, center, CELL_SIZE//2 - 5, 3)
                    text = self.font_piece.render("O", True, O_COLOR)
                    self.screen.blit(text, text.get_rect(center=center))

    def draw_info_bar(self, message):
        info_rect = pygame.Rect(0, WINDOW_H - 80, WINDOW_W, 80)
        pygame.draw.rect(self.screen, BG_COLOR, info_rect)
        pygame.draw.line(self.screen, LINE_COLOR, (0, WINDOW_H - 80), (WINDOW_W, WINDOW_H - 80), 2)
        
        text_surf = self.font_info.render(message, True, TEXT_COLOR)
        self.screen.blit(text_surf, (MARGIN, WINDOW_H - 55))

    def draw_buttons(self):
        mouse_pos = pygame.mouse.get_pos()
        
        # Nút Trở về Menu
        btn_menu_rect = pygame.Rect(MARGIN, WINDOW_H - 60, 100, 40)
        is_hover_menu = btn_menu_rect.collidepoint(mouse_pos)
        color_menu = BTN_HOVER if is_hover_menu else BTN_COLOR
        pygame.draw.rect(self.screen, color_menu, btn_menu_rect, border_radius=5)
        text_surf_menu = self.font_btn.render("Menu", True, (255, 255, 255))
        self.screen.blit(text_surf_menu, text_surf_menu.get_rect(center=btn_menu_rect.center))
        
        # Nút Chơi lại
        btn_replay_rect = pygame.Rect(WINDOW_W - MARGIN - 120, WINDOW_H - 60, 120, 40)
        is_hover_replay = btn_replay_rect.collidepoint(mouse_pos)
        color_replay = BTN_HOVER if is_hover_replay else BTN_COLOR
        pygame.draw.rect(self.screen, color_replay, btn_replay_rect, border_radius=5)
        text_surf_replay = self.font_btn.render("Chơi lại", True, (255, 255, 255))
        self.screen.blit(text_surf_replay, text_surf_replay.get_rect(center=btn_replay_rect.center))
        
        return btn_menu_rect, btn_replay_rect

    def pixel_to_cell(self, x, y):
        board_pixel_size = CELL_SIZE * BOARD_SIZE
        if MARGIN <= x < MARGIN + board_pixel_size and MARGIN <= y < MARGIN + board_pixel_size:
            col = (x - MARGIN) // CELL_SIZE
            row = (y - MARGIN) // CELL_SIZE
            return row, col
        return None

    def animate_ai_thinking(self):
        self.thinking = True
        self.draw_board()
        self.draw_pieces()
        self.draw_info_bar("Máy đang suy nghĩ...")
        self.draw_buttons()
        pygame.display.flip()

    def show_result_popup(self, message):
        overlay = pygame.Surface((WINDOW_W, WINDOW_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        popup_rect = pygame.Rect(WINDOW_W//2 - 150, WINDOW_H//2 - 100, 300, 200)
        pygame.draw.rect(self.screen, BG_COLOR, popup_rect, border_radius=15)
        pygame.draw.rect(self.screen, LINE_COLOR, popup_rect, 3, border_radius=15)
        
        msg_surf = self.font_popup.render(message, True, TEXT_COLOR)
        self.screen.blit(msg_surf, msg_surf.get_rect(center=(WINDOW_W//2, WINDOW_H//2 - 20)))
        
        sub_surf = self.font_info.render("Click để chơi lại", True, TEXT_COLOR)
        self.screen.blit(sub_surf, sub_surf.get_rect(center=(WINDOW_W//2, WINDOW_H//2 + 30)))

    def check_game_over(self):
        terminal = self.board.is_terminal()
        if terminal:
            self.is_game_over = True
            state, winner = terminal
            if state == 'win':
                self.winner = winner
            elif state == 'draw':
                self.winner = 'draw'
            return True
        return False

    def reset_game(self):
        self.board.__init__()
        self.current_player = 1
        self.last_move = None
        self.is_game_over = False
        self.winner = None
        self.thinking = False

    def get_status_message(self):
        if self.is_game_over:
            if self.winner == 'draw':
                return "Hòa!"
            elif self.winner == 1:
                return "X Thắng!"
            else:
                return "O Thắng!"
        if self.current_player == 1:
            return "Lượt của bạn (X)" if self.game_mode == 'PvAI' else "Lượt của Người 1 (X)"
        else:
            return "Lượt của máy (O)" if self.game_mode == 'PvAI' else "Lượt của Người 2 (O)"

    def run(self):
        clock = pygame.time.Clock()
        running = True
        
        while running:
            mouse_pos = pygame.mouse.get_pos()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                    
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    btn_menu_rect, btn_replay_rect = self.draw_buttons()
                    
                    if btn_menu_rect.collidepoint(event.pos):
                        return True # Yêu cầu quay lại Menu
                        
                    if btn_replay_rect.collidepoint(event.pos):
                        self.reset_game()
                        continue
                        
                    if self.is_game_over:
                        self.reset_game()
                        continue
                        
                    if not self.thinking:
                        # Người chơi đi
                        if self.game_mode == 'PvP' or (self.game_mode == 'PvAI' and self.current_player == 1):
                            cell = self.pixel_to_cell(event.pos[0], event.pos[1])
                            if cell:
                                r, c = cell
                                if self.board.make_move(r, c, self.current_player):
                                    self.last_move = (r, c)
                                    print(f"[Player {self.current_player}] Nước đi: ({r},{c})")
                                    if not self.check_game_over():
                                        self.current_player = 2 if self.current_player == 1 else 1

            # AI đi
            if not self.is_game_over and self.game_mode == 'PvAI' and self.current_player == 2:
                self.animate_ai_thinking()
                start_time = time.time()
                
                # Gọi AI
                best_move = self.ai.get_best_move(self.board, 2)
                end_time = time.time()
                
                if best_move:
                    r, c = best_move
                    self.board.make_move(r, c, 2)
                    self.last_move = (r, c)
                    print(f"[AI] Nước đi: ({r},{c}) | Time: {end_time - start_time:.2f}s")
                
                self.thinking = False
                if not self.check_game_over():
                    self.current_player = 1

            self.draw_board()
            self.draw_pieces()
            self.draw_info_bar(self.get_status_message())
            self.draw_buttons()
            
            if self.is_game_over:
                if self.winner == 'draw':
                    msg = "Hòa!"
                else:
                    player_name = "Bạn" if (self.game_mode == 'PvAI' and self.winner == 1) else ("Máy" if self.game_mode == 'PvAI' else f"Người chơi {self.winner}")
                    msg = f"{player_name} thắng! 🎉"
                self.show_result_popup(msg)
                
            pygame.display.flip()
            clock.tick(60)
            
        return False
