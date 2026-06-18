# -*- coding: utf-8 -*-
"""
board.py - Quản lý trạng thái bàn cờ Caro 20x20.

"""


class Board:
    """
    Class đại diện cho bàn cờ Caro 20x20.
    """

    def __init__(self, size=20):
        """
        Khởi tạo bàn cờ trống.

        """
        if size < 9:
            raise ValueError(
                f"Kích thước bàn cờ phải tối thiểu 9x9 (Gomoku 4 quân), "
                f"nhưng nhận được {size}x{size}"
            )
        self.size = size
        # Tạo ma trận kích thước size x size, tất cả ô ban đầu đều trống (giá trị 0)
        self.grid = [[0 for _ in range(self.size)] for _ in range(self.size)]

    # ================================================================
    # THỰC HIỆN VÀ HOÀN TÁC NƯỚC ĐI
    # ================================================================

    def make_move(self, row, col, player):
        """
        Thực hiện nước đi: đặt quân 'player' vào ô (row, col).

        """
        if self.is_valid_move(row, col):
            self.grid[row][col] = player
            return True
        return False

    def undo_move(self, row, col):
        """
        Hoàn tác (hủy) nước đi tại ô (row, col).
        """
        if 0 <= row < self.size and 0 <= col < self.size:
            self.grid[row][col] = 0

    # ================================================================
    # KIỂM TRA NƯỚC ĐI HỢP LỆ
    # ================================================================

    def is_valid_move(self, row, col):
        """
        Kiểm tra nước đi tại (row, col) có hợp lệ không.

        """
        return (0 <= row < self.size
                and 0 <= col < self.size
                and self.grid[row][col] == 0)

    def get_valid_moves(self):
        """
        Trả về danh sách các nước đi hợp lệ (ô trống gần quân cờ).

        """
        moves = set()
        has_piece = False  # Đánh dấu bàn cờ có quân nào chưa

        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != 0:
                    has_piece = True
                    # Duyệt 8 ô lân cận (bán kính 1)
                    for dr in range(-1, 2):
                        for dc in range(-1, 2):
                            if dr == 0 and dc == 0:
                                continue  # Bỏ qua chính ô đang xét
                            nr, nc = r + dr, c + dc
                            # Chỉ thêm nếu nằm trong bàn cờ VÀ ô trống
                            if (0 <= nr < self.size
                                    and 0 <= nc < self.size
                                    and self.grid[nr][nc] == 0):
                                moves.add((nr, nc))

        # Bàn cờ trống → đi ô trung tâm
        if not has_piece:
            return [(self.size // 2, self.size // 2)]

        return list(moves)

    # ================================================================
    # KIỂM TRA ĐIỀU KIỆN THẮNG
    # ================================================================

    def check_winner(self, player):
        """
        Kiểm tra người chơi 'player' có đạt 4 quân liên tiếp không.

        """
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == player:
                    # Hướng 1: Ngang (→) - kiểm tra 4 ô liên tiếp cùng hàng
                    if (c + 3 < self.size
                            and all(self.grid[r][c + i] == player
                                    for i in range(4))):
                        return True

                    # Hướng 2: Dọc (↓) - kiểm tra 4 ô liên tiếp cùng cột
                    if (r + 3 < self.size
                            and all(self.grid[r + i][c] == player
                                    for i in range(4))):
                        return True

                    # Hướng 3: Chéo xuống (↘) - hàng tăng, cột tăng
                    if (r + 3 < self.size and c + 3 < self.size
                            and all(self.grid[r + i][c + i] == player
                                    for i in range(4))):
                        return True

                    # Hướng 4: Chéo lên (↗) - hàng tăng, cột giảm
                    if (r + 3 < self.size and c - 3 >= 0
                            and all(self.grid[r + i][c - i] == player
                                    for i in range(4))):
                        return True

        return False

    # ================================================================
    # KIỂM TRA HÒA VÀ TRẠNG THÁI KẾT THÚC
    # ================================================================

    def is_full(self):
        """
        Kiểm tra bàn cờ đã đầy (không còn ô trống) hay chưa.

        """
        for row in self.grid:
            if 0 in row:
                return False
        return True

    def is_terminal(self):
        """
        Kiểm tra trạng thái kết thúc của trò chơi.

        """
        if self.check_winner(1):
            return ('win', 1)
        if self.check_winner(2):
            return ('win', 2)
        if self.is_full():
            return ('draw', None)
        return None

    # ================================================================
    # TIỆN ÍCH
    # ================================================================

    def copy(self):
        """
        Tạo bản sao (deep copy) của bàn cờ hiện tại.

        """
        new_board = Board(self.size)
        new_board.grid = [row[:] for row in self.grid]
        return new_board

    def display(self):
        """
        In bàn cờ ra console (dùng để debug và báo cáo).

        Ký hiệu:
          '.' = Ô trống
          'X' = Quân người chơi 1
          'O' = Quân máy/người chơi 2
        """
        # In header cột
        header = "    " + " ".join(f"{c:2d}" for c in range(self.size))
        print(header)
        print("   " + "-" * (self.size * 3 + 1))

        for r in range(self.size):
            row_str = f"{r:2d} |"
            for c in range(self.size):
                val = self.grid[r][c]
                if val == 1:
                    row_str += " X"
                elif val == 2:
                    row_str += " O"
                else:
                    row_str += " ."
            print(row_str)
