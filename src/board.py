class Board:
    """Class đại diện cho bàn cờ Caro 9x9."""
    
    def __init__(self):
        self.size = 20
        # 0: trống, 1: X (người 1), 2: O (người 2/máy)
        self.grid = [[0 for _ in range(self.size)] for _ in range(self.size)]
        
    def make_move(self, row, col, player):
        """Thực hiện nước đi nếu hợp lệ."""
        if self.is_valid_move(row, col):
            self.grid[row][col] = player
            return True
        return False
        
    def is_valid_move(self, row, col):
        """Kiểm tra nước đi có hợp lệ không (nằm trong bàn cờ và ô trống)."""
        return 0 <= row < self.size and 0 <= col < self.size and self.grid[row][col] == 0
        
    def get_valid_moves(self):
        """Trả về danh sách các (row, col) còn trống xung quanh quân cờ (bán kính 2)."""
        moves = set()
        has_piece = False
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != 0:
                    has_piece = True
                    for dr in range(-1, 2):
                        for dc in range(-1, 2):
                            if dr == 0 and dc == 0: continue
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < self.size and 0 <= nc < self.size and self.grid[nr][nc] == 0:
                                moves.add((nr, nc))
        
        if not has_piece:
            return [(self.size // 2, self.size // 2)]
        return list(moves)
        
    def undo_move(self, row, col):
        """Hủy nước đi tại (row, col), dùng cho thuật toán Minimax."""
        if 0 <= row < self.size and 0 <= col < self.size:
            self.grid[row][col] = 0
            
    def is_full(self):
        """Kiểm tra bàn cờ đã đầy chưa."""
        for row in self.grid:
            if 0 in row:
                return False
        return True
        
    def copy(self):
        """Tạo bản sao trạng thái của bàn cờ."""
        new_board = Board()
        new_board.grid = [row[:] for row in self.grid]
        return new_board
        
    def check_winner(self, player):
        """Kiểm tra người chơi (player) có 4 quân liên tiếp không."""
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == player:
                    # Ngang
                    if c + 3 < self.size and all(self.grid[r][c+i] == player for i in range(4)):
                        return True
                    # Dọc
                    if r + 3 < self.size and all(self.grid[r+i][c] == player for i in range(4)):
                        return True
                    # Chéo (\)
                    if r + 3 < self.size and c + 3 < self.size and all(self.grid[r+i][c+i] == player for i in range(4)):
                        return True
                    # Chéo (/)
                    if r + 3 < self.size and c - 3 >= 0 and all(self.grid[r+i][c-i] == player for i in range(4)):
                        return True
        return False

    def is_terminal(self):
        """Trả về trạng thái kết thúc trò chơi. Trả về ('win', player) hoặc ('draw', None) hoặc None."""
        if self.check_winner(1):
            return ('win', 1)
        if self.check_winner(2):
            return ('win', 2)
        if self.is_full():
            return ('draw', None)
        return None
