# -*- coding: utf-8 -*-
"""
board.py - Quản lý trạng thái bàn cờ Caro 20x20.

Mô tả:
    File này chứa class Board, đảm nhận toàn bộ logic liên quan đến bàn cờ:
      - Khởi tạo bàn cờ trống kích thước 20x20.
      - Thực hiện / hoàn tác nước đi (dùng cho thuật toán Minimax).
      - Kiểm tra nước đi hợp lệ.
      - Kiểm tra điều kiện thắng: 4 quân liên tiếp (ngang, dọc, chéo).
      - Kiểm tra hòa (bàn cờ đầy).
      - Sinh danh sách các nước đi hợp lệ (chỉ xét ô gần quân cờ).

Quy ước ký hiệu:
    0  →  Ô trống ('.')
    1  →  Quân X (Người chơi - MIN trong Minimax)
    2  →  Quân O (Máy/AI - MAX trong Minimax)

Luật thắng:
    Có đúng 4 quân liên tiếp theo hàng ngang, dọc, hoặc chéo.
    KHÔNG áp dụng luật chặn hai đầu (tức 4 quân liên tiếp là thắng
    bất kể hai đầu bị chặn hay không).

Tác giả: [Tên sinh viên]
Môn: Cơ sở Trí tuệ nhân tạo
"""


class Board:
    """
    Class đại diện cho bàn cờ Caro 20x20.

    Attributes:
        size (int): Kích thước bàn cờ (20x20).
        grid (list[list[int]]): Ma trận 2D lưu trạng thái bàn cờ.
            - 0: Ô trống
            - 1: Quân X (Người chơi)
            - 2: Quân O (Máy/AI)
    """

    def __init__(self, size=20):
        """
        Khởi tạo bàn cờ trống.

        Args:
            size (int): Kích thước bàn cờ. Mặc định là 20.
                        Tối thiểu phải là 9x9 (Gomoku 4 quân).

        Raises:
            ValueError: Nếu size < 9.

        Ví dụ:
            >>> board = Board()
            >>> board.size
            20
            >>> board.grid[0][0]  # Ô trống
            0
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

        Chỉ đặt quân nếu nước đi hợp lệ (ô trống và nằm trong bàn cờ).
        Phương thức này được gọi bởi cả người chơi và thuật toán AI.

        Args:
            row (int): Chỉ số hàng (0 đến size-1).
            col (int): Chỉ số cột (0 đến size-1).
            player (int): Người đặt quân (1=X hoặc 2=O).

        Returns:
            bool: True nếu đặt quân thành công, False nếu nước đi không hợp lệ.

        Ví dụ:
            >>> board = Board()
            >>> board.make_move(10, 10, 1)  # X đặt tại (10, 10)
            True
            >>> board.make_move(10, 10, 2)  # Ô đã có quân → thất bại
            False
        """
        if self.is_valid_move(row, col):
            self.grid[row][col] = player
            return True
        return False

    def undo_move(self, row, col):
        """
        Hoàn tác (hủy) nước đi tại ô (row, col).

        Đặt lại ô về trạng thái trống (0). Phương thức này rất quan trọng
        cho thuật toán Minimax và Alpha-Beta Pruning, vì cần thử nhiều
        nước đi rồi hoàn tác để khám phá cây trò chơi.

        Args:
            row (int): Chỉ số hàng.
            col (int): Chỉ số cột.
        """
        if 0 <= row < self.size and 0 <= col < self.size:
            self.grid[row][col] = 0

    # ================================================================
    # KIỂM TRA NƯỚC ĐI HỢP LỆ
    # ================================================================

    def is_valid_move(self, row, col):
        """
        Kiểm tra nước đi tại (row, col) có hợp lệ không.

        Một nước đi hợp lệ khi:
          1. Tọa độ nằm trong phạm vi bàn cờ (0 ≤ row, col < size).
          2. Ô tại vị trí đó đang trống (giá trị = 0).

        Args:
            row (int): Chỉ số hàng.
            col (int): Chỉ số cột.

        Returns:
            bool: True nếu nước đi hợp lệ, False nếu không.
        """
        return (0 <= row < self.size
                and 0 <= col < self.size
                and self.grid[row][col] == 0)

    def get_valid_moves(self):
        """
        Trả về danh sách các nước đi hợp lệ (ô trống gần quân cờ).

        Thay vì xét tất cả 400 ô (20x20), chỉ xét các ô trống nằm
        trong bán kính 1 ô xung quanh các quân cờ đã đặt. Điều này
        giúp giảm đáng kể số nhánh trong cây tìm kiếm Minimax.

        Trường hợp đặc biệt: Nếu bàn cờ hoàn toàn trống, trả về
        ô trung tâm (10, 10) vì đây là vị trí chiến lược tốt nhất.

        Returns:
            list[tuple[int, int]]: Danh sách các tọa độ (row, col) hợp lệ.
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

        Quét toàn bộ bàn cờ theo 4 hướng:
          1. Ngang (→): cùng hàng, cột tăng dần.
          2. Dọc (↓): cùng cột, hàng tăng dần.
          3. Chéo xuống (↘): hàng và cột đều tăng.
          4. Chéo lên (↗): hàng tăng, cột giảm.

        Luật: Chỉ cần có 4 quân liên tiếp là thắng, KHÔNG xét chặn hai đầu.

        Args:
            player (int): Người chơi cần kiểm tra (1=X hoặc 2=O).

        Returns:
            bool: True nếu player có 4 quân liên tiếp, False nếu không.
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

        Returns:
            bool: True nếu tất cả 400 ô đều đã có quân, False nếu còn ô trống.
        """
        for row in self.grid:
            if 0 in row:
                return False
        return True

    def is_terminal(self):
        """
        Kiểm tra trạng thái kết thúc của trò chơi.

        Trò chơi kết thúc khi:
          - Có người thắng (4 quân liên tiếp).
          - Hòa (bàn cờ đầy, không ai thắng).

        Returns:
            tuple | None:
                - ('win', 1) nếu X thắng.
                - ('win', 2) nếu O thắng.
                - ('draw', None) nếu hòa.
                - None nếu trò chơi chưa kết thúc.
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

        Dùng khi cần giữ nguyên trạng thái gốc trong quá trình
        mô phỏng các nước đi.

        Returns:
            Board: Một đối tượng Board mới với cùng trạng thái.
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
