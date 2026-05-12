
class CaroEvaluator:
    def __init__(self, level=1):
        """Khởi tạo evaluator (giữ tham số level để tương thích với ai.py)"""
        self.level = level

    def evaluate_window(self, window, player, opponent):
        """Chấm điểm cho 1 cụm 4 ô liên tiếp"""
        score = 0
        p_count = window.count(player)
        o_count = window.count(opponent)
        empty_count = window.count(0) # Giả định ô trống là 0 trên lưới 20x20

        # Ưu tiên tấn công (Cộng điểm nếu chỉ có quân mình)
        if p_count == 4:
            score += 1000000
        elif p_count == 3 and empty_count == 1:
            score += 5000
        elif p_count == 2 and empty_count == 2:
            score += 100
        elif p_count == 1 and empty_count == 3:
            score += 10

        # Ưu tiên phòng thủ cực gắt (Trừ điểm nếu đối thủ sắp hoàn thành cụm)
        if o_count == 4:
            score -= 1000000
        elif o_count == 3 and empty_count == 1:
            score -= 10000  # Phải chặn 3 của đối thủ ngay lập tức (trừ điểm nặng hơn tấn công)
        elif o_count == 2 and empty_count == 2:
            score -= 150
        elif o_count == 1 and empty_count == 3:
            score -= 15

        return score

    def evaluate(self, board_state, player):
        """
        Quét toàn bộ bàn cờ để tính tổng điểm.
        Thay thế hoàn toàn logic phân tích nước đôi, đầu mở phức tạp cũ.
        """
        total_score = 0
        size = board_state.size
        grid = board_state.grid
        opponent = 3 - player

        # 1. Chấm điểm theo hàng ngang
        for r in range(size):
            for c in range(size - 3):
                window = [grid[r][c+i] for i in range(4)]
                total_score += self.evaluate_window(window, player, opponent)

        # 2. Chấm điểm theo hàng dọc
        for c in range(size):
            for r in range(size - 3):
                window = [grid[r+i][c] for i in range(4)]
                total_score += self.evaluate_window(window, player, opponent)

        # 3. Chấm điểm theo đường chéo chính (\)
        for r in range(size - 3):
            for c in range(size - 3):
                window = [grid[r+i][c+i] for i in range(4)]
                total_score += self.evaluate_window(window, player, opponent)

        # 4. Chấm điểm theo đường chéo phụ (/)
        for r in range(size - 3):
            for c in range(size):
                if c - 3 >= 0:
                    window = [grid[r+i][c-i] for i in range(4)]
                    total_score += self.evaluate_window(window, player, opponent)

        return total_score

    def quick_move_score(self, board_state, row, col, player):
        """
        Đánh giá siêu tốc 1 ô để dùng cho việc sắp xếp nước đi (Move Ordering).
        Chỉ quét 4 hướng xung quanh ô (row, col) ở khoảng cách gần.
        """
        score = 0
        size = board_state.size
        grid = board_state.grid
        opponent = 3 - player
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for dr, dc in directions:
            my_count = 1
            opp_adjacent = 0

            for sign in [1, -1]:
                for i in range(1, 4):  # Chỉ quét bán kính 3 ô
                    nr = row + sign * dr * i
                    nc = col + sign * dc * i
                    
                    if 0 <= nr < size and 0 <= nc < size:
                        if grid[nr][nc] == player:
                            my_count += 1
                        elif grid[nr][nc] == opponent:
                            if i <= 2: 
                                opp_adjacent += 1
                            break
                        else:
                            break  # Gặp ô trống thì dừng hướng này
                    else:
                        break

            # Cộng điểm nếu tạo được chuỗi
            if my_count >= 4:
                score += 100000
            elif my_count == 3:
                score += 5000
            elif my_count == 2:
                score += 200

            # Cộng điểm nếu ô này giúp chặn sát đối thủ
            if opp_adjacent > 0:
                score += opp_adjacent * 300
                
        # Khuyến khích đánh gần trung tâm (ưu tiên nhẹ)
        center = size / 2.0
        dist = abs(row - center) + abs(col - center)
        score += max(0, int((size - dist)))

        return score

# Hàm tương thích ngược nếu có chỗ nào gọi trực tiếp evaluate()
_default_evaluator = CaroEvaluator(level=1)
def evaluate(board, ai_player):
    return _default_evaluator.evaluate(board, ai_player)