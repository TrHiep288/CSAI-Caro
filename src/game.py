from src.board import Board
from src.ui import print_board, get_player_move

class Game:
    """Lớp điều phối trò chơi."""
    
    def __init__(self):
        self.board = Board()
        self.current_player = 1 # 1: X (người 1), 2: O (người 2/máy)
        
    def switch_player(self):
        """Chuyển đổi lượt chơi."""
        self.current_player = 2 if self.current_player == 1 else 1
        
    def play(self):
        """Vòng lặp chính của trò chơi."""
        print("=== CHÀO MỪNG ĐẾN VỚI GAME CỜ CARO ===")
        print("Quy tắc: Gomoku 4 quân (Không chặn 2 đầu).")
        print("Giai đoạn 1: 2 người chơi console (Người 1 là X, Người 2 là O).")
        
        while True:
            print()
            print_board(self.board)
            
            if self.current_player == 1:
                print(">>> Lượt của Người chơi 1 (X):")
            else:
                print(">>> Lượt của Người chơi 2 (O):")
                
            row, col = get_player_move(self.board)
            self.board.make_move(row, col, self.current_player)
            print(f"-> Người chơi {self.current_player} vừa đánh tại ({row}, {col})")
            
            terminal_state = self.board.is_terminal()
            if terminal_state is not None:
                print()
                print_board(self.board) # In lại bàn cờ cuối cùng
                state, winner = terminal_state
                if state == 'win':
                    if winner == 1:
                        print("🎉 CHÚC MỪNG! Người chơi 1 (X) đã chiến thắng!")
                    else:
                        print("🎉 CHÚC MỪNG! Người chơi 2 (O) đã chiến thắng!")
                elif state == 'draw':
                    print("🤝 HÒA! Bàn cờ đã đầy.")
                break
                
            self.switch_player()
