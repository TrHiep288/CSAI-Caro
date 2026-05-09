import pygame
import sys

# Khởi tạo pygame
pygame.init()

# Cài đặt màu sắc, font
BG_COLOR = (245, 210, 140)
TEXT_COLOR = (30, 30, 30)
BTN_COLOR = (100, 160, 100)
BTN_HOVER = (130, 200, 130)

font_title = pygame.font.SysFont("segoeui", 40, bold=True)
font_text = pygame.font.SysFont("segoeui", 24)
font_btn = pygame.font.SysFont("segoeui", 24, bold=True)

def draw_button(surface, text, rect, mouse_pos):
    """Vẽ nút và trả về True nếu đang hover."""
    is_hover = rect.collidepoint(mouse_pos)
    color = BTN_HOVER if is_hover else BTN_COLOR
    pygame.draw.rect(surface, color, rect, border_radius=8)
    
    text_surf = font_btn.render(text, True, (255, 255, 255))
    text_rect = text_surf.get_rect(center=rect.center)
    surface.blit(text_surf, text_rect)
    return is_hover

def show_menu():
    """Màn hình menu chọn chế độ."""
    width, height = 600, 500
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Cờ Caro AI - Menu")
    
    clock = pygame.time.Clock()
    
    mode = "PvAI" # Mặc định
    depth = 3     # Mặc định
    
    # Định nghĩa các vùng click
    btn_pvp_rect = pygame.Rect(150, 150, 300, 50)
    btn_pvai_rect = pygame.Rect(150, 220, 300, 50)
    
    btn_easy_rect = pygame.Rect(100, 300, 120, 40)
    btn_med_rect = pygame.Rect(240, 300, 120, 40)
    btn_hard_rect = pygame.Rect(380, 300, 120, 40)
    
    btn_start_rect = pygame.Rect(200, 400, 200, 60)
    
    while True:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if btn_pvp_rect.collidepoint(mouse_pos):
                        mode = "PvP"
                    elif btn_pvai_rect.collidepoint(mouse_pos):
                        mode = "PvAI"
                        
                    if mode == "PvAI":
                        if btn_easy_rect.collidepoint(mouse_pos):
                            depth = 1
                        elif btn_med_rect.collidepoint(mouse_pos):
                            depth = 3
                        elif btn_hard_rect.collidepoint(mouse_pos):
                            depth = 5
                            
                    if btn_start_rect.collidepoint(mouse_pos):
                        return mode, depth
        
        screen.fill(BG_COLOR)
        
        # Tiêu đề
        title_surf = font_title.render("🎮 CỜ CARO AI", True, TEXT_COLOR)
        screen.blit(title_surf, title_surf.get_rect(center=(width//2, 80)))
        
        # Nút chế độ
        draw_button(screen, "Người vs Người" + (" (Đã chọn)" if mode == "PvP" else ""), btn_pvp_rect, mouse_pos)
        draw_button(screen, "Người vs Máy" + (" (Đã chọn)" if mode == "PvAI" else ""), btn_pvai_rect, mouse_pos)
        
        # Phần chọn độ khó nếu là PvAI
        if mode == "PvAI":
            diff_text = font_text.render("Chọn độ khó AI:", True, TEXT_COLOR)
            screen.blit(diff_text, (width//2 - diff_text.get_width()//2, 275))
            
            # Vẽ 3 nút
            color_easy = BTN_HOVER if depth == 1 else BTN_COLOR
            pygame.draw.rect(screen, color_easy, btn_easy_rect, border_radius=5)
            t_e = font_text.render("Dễ (d=1)", True, (255,255,255))
            screen.blit(t_e, t_e.get_rect(center=btn_easy_rect.center))
            
            color_med = BTN_HOVER if depth == 3 else BTN_COLOR
            pygame.draw.rect(screen, color_med, btn_med_rect, border_radius=5)
            t_m = font_text.render("Vừa (d=3)", True, (255,255,255))
            screen.blit(t_m, t_m.get_rect(center=btn_med_rect.center))
            
            color_hard = BTN_HOVER if depth == 5 else BTN_COLOR
            pygame.draw.rect(screen, color_hard, btn_hard_rect, border_radius=5)
            t_h = font_text.render("Khó (d=5)", True, (255,255,255))
            screen.blit(t_h, t_h.get_rect(center=btn_hard_rect.center))
            
        # Nút Bắt đầu
        draw_button(screen, "Bắt Đầu", btn_start_rect, mouse_pos)
        
        pygame.display.flip()
        clock.tick(60)
