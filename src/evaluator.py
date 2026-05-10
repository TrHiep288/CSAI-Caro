# -*- coding: utf-8 -*-
"""
evaluator.py - Hàm đánh giá heuristic cho trạng thái bàn cờ Caro.

Ba mức đánh giá tương ứng 3 cấp độ AI:
  - Basic  (Easy):   Chỉ dùng window scanning đơn giản
  - Medium:          Window + Chain scanning, cân bằng tấn công/phòng thủ
  - Advanced (Hard): Full: Window + Chain + Threat detection +
                     Double-threat + Center control + Penalty

Quy tắc: Thắng khi có 4 quân liên tiếp. Không xét luật chặn hai đầu.
Tác giả: [Tên sinh viên]
Môn: Cơ sở Trí tuệ nhân tạo
"""


class CaroEvaluator:
    """
    Đánh giá heuristic bàn cờ Caro đa cấp độ.

    Ý tưởng chính:
      - Quét bàn cờ theo 4 hướng (ngang, dọc, 2 đường chéo).
      - Đếm mẫu hình (pattern) quân cờ trong cửa sổ 4 ô và chuỗi liên tiếp.
      - Chấm điểm dựa trên số quân liên tiếp + số đầu mở.
      - Điểm dương = có lợi cho AI, điểm âm = bất lợi.

    Attributes:
        level (int): Mức đánh giá (0=basic, 1=medium, 2=advanced).
    """

    # 4 hướng quét: ngang, dọc, chéo xuống (\), chéo lên (/)
    DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]

    # ================================================================
    # BẢNG ĐIỂM WINDOW SCANNING
    # Giải thích: Quét từng cửa sổ 4 ô liên tiếp. Nếu cửa sổ chỉ chứa
    # quân của 1 bên (không bị đối thủ chặn), cho điểm theo số quân.
    # ================================================================
    WINDOW_SCORES_BASIC = {4: 100_000, 3: 500, 2: 50, 1: 5}
    WINDOW_SCORES_ADVANCED = {4: 100_000, 3: 8_000, 2: 400, 1: 10}

    # ================================================================
    # BẢNG ĐIỂM CHAIN SCANNING (chuỗi liên tiếp + đầu mở)
    # chain_scores[số_quân][số_đầu_mở]
    # Ví dụ: 3 quân mở 2 đầu (.OOO.) = 100_000 (gần thắng chắc)
    #         3 quân mở 1 đầu (XOOO.) = 8_000 (nguy hiểm)
    # ================================================================
    CHAIN_SCORES = {
        4: {0: 100_000, 1: 100_000, 2: 100_000},  # 4 liên tiếp = thắng
        3: {0: 0,       1: 8_000,   2: 100_000},   # 3 mở 2 đầu ≈ thắng
        2: {0: 0,       1: 200,     2: 2_000},      # 2 mở 2 đầu = tiềm năng
        1: {0: 0,       1: 5,       2: 15},
    }

    # ================================================================
    # BẢNG PHẠT THREAT (chỉ cho Hard mode)
    # Phạt nặng khi để đối thủ có pattern nguy hiểm
    # ================================================================
    THREAT_PENALTY = {
        'open_3': -50_000,    # Đối thủ có 3 mở 2 đầu → cực kỳ nguy hiểm
        'half_3': -8_000,     # Đối thủ có 3 mở 1 đầu
        'open_2': -1_500,     # Đối thủ có 2 mở 2 đầu
    }
    DOUBLE_THREAT_BONUS = 60_000  # Thưởng nước đôi (2 threat cùng lúc)

    def __init__(self, level=2):
        """
        Khởi tạo evaluator.

        Args:
            level (int): 0=basic (Easy), 1=medium, 2=advanced (Hard).
        """
        self.level = level

    def evaluate(self, board_state, player):
        """
        Đánh giá trạng thái bàn cờ từ góc nhìn của player.

        Hàm này là điểm vào chính, dispatch sang hàm phù hợp theo level.
        Điểm dương = có lợi cho player, âm = bất lợi.

        Args:
            board_state: Đối tượng Board.
            player (int): Quân cần đánh giá (1=X hoặc 2=O).

        Returns:
            float: Điểm heuristic của trạng thái bàn cờ.
        """
        if self.level == 0:
            return self._evaluate_basic(board_state, player)
        elif self.level == 1:
            return self._evaluate_medium(board_state, player)
        else:
            return self._evaluate_advanced(board_state, player)

    # ================================================================
    # LEVEL 0: BASIC (cho Easy mode)
    # Chỉ dùng window scanning, không phân biệt tấn công/thủ mạnh
    # ================================================================
    def _evaluate_basic(self, board_state, player):
        """Đánh giá đơn giản: chênh lệch điểm window scanning 2 bên."""
        opponent = 3 - player
        my_score = self._window_score(board_state, player, self.WINDOW_SCORES_BASIC)
        opp_score = self._window_score(board_state, opponent, self.WINDOW_SCORES_BASIC)
        return my_score - opp_score

    # ================================================================
    # LEVEL 1: MEDIUM
    # Window + Chain, phòng thủ hơi ưu tiên hơn tấn công
    # ================================================================
    def _evaluate_medium(self, board_state, player):
        """Đánh giá trung bình: kết hợp window + chain scanning."""
        opponent = 3 - player
        my_window = self._window_score(board_state, player, self.WINDOW_SCORES_ADVANCED)
        opp_window = self._window_score(board_state, opponent, self.WINDOW_SCORES_ADVANCED)
        my_chain = self._chain_score(board_state, player)
        opp_chain = self._chain_score(board_state, opponent)
        my_total = my_window + my_chain
        opp_total = opp_window + opp_chain
        # Hệ số 1.05 (tấn công) vs 1.1 (phòng thủ) → AI ưu tiên chặn
        return my_total * 1.05 - opp_total * 1.1

    # ================================================================
    # LEVEL 2: ADVANCED (cho Hard mode)
    # Full: window + chain + threat + double-threat + center control
    # ================================================================
    def _evaluate_advanced(self, board_state, player):
        """
        Đánh giá nâng cao: phát hiện nước đôi, phạt lỗi,
        thưởng kiểm soát trung tâm.
        """
        opponent = 3 - player
        size = board_state.size

        # Điểm cơ bản từ 2 phương pháp quét
        my_window = self._window_score(board_state, player, self.WINDOW_SCORES_ADVANCED)
        opp_window = self._window_score(board_state, opponent, self.WINDOW_SCORES_ADVANCED)
        my_chain = self._chain_score(board_state, player)
        opp_chain = self._chain_score(board_state, opponent)

        # Phân tích threat nâng cao
        my_threats = self._analyze_threats(board_state, player)
        opp_threats = self._analyze_threats(board_state, opponent)

        # Điểm kiểm soát trung tâm
        center_bonus = self._center_control_score(board_state, player, size)

        my_total = my_window + my_chain
        opp_total = opp_window + opp_chain

        # Thưởng nước đôi cho AI (2 open_3 hoặc open_3 + half_3)
        if my_threats['open_3'] >= 2 or (my_threats['open_3'] >= 1 and my_threats['half_3'] >= 1):
            my_total += self.DOUBLE_THREAT_BONUS

        # Phạt nặng nếu đối thủ có threat nguy hiểm
        if opp_threats['open_3'] >= 1:
            opp_total += abs(self.THREAT_PENALTY['open_3']) * opp_threats['open_3']
        if opp_threats['half_3'] >= 1:
            opp_total += abs(self.THREAT_PENALTY['half_3']) * opp_threats['half_3']
        if opp_threats['open_2'] >= 2:
            opp_total += abs(self.THREAT_PENALTY['open_2']) * opp_threats['open_2']

        # Phạt nước đôi đối thủ
        if opp_threats['open_3'] >= 2 or (opp_threats['open_3'] >= 1 and opp_threats['half_3'] >= 1):
            opp_total += self.DOUBLE_THREAT_BONUS

        return my_total * 1.05 - opp_total * 1.15 + center_bonus

    # ================================================================
    # PHƯƠNG PHÁP 1: Window-based scanning
    # Quét mọi cửa sổ 4 ô liên tiếp theo 4 hướng.
    # Ưu điểm: Tự nhiên phát hiện gap patterns (O.OO, OO.O).
    # ================================================================
    def _window_score(self, board_state, player, score_table):
        """
        Quét tất cả cửa sổ (window) 4 ô liên tiếp.

        Với mỗi cửa sổ, đếm số quân player và đối thủ:
          - Nếu chỉ có quân player → cho điểm theo số quân.
          - Nếu có quân đối thủ → cửa sổ bị "chặn", bỏ qua.

        Ví dụ cửa sổ ngang tại hàng 5, cột 3-6: [O, ., O, O]
        → p_count=3, o_count=0 → score += 8000 (3 quân, Advanced)

        Args:
            board_state: Đối tượng Board.
            player (int): Quân cần đánh giá.
            score_table (dict): Bảng điểm {count: score}.

        Returns:
            int: Tổng điểm window scanning.
        """
        score = 0
        size = board_state.size
        grid = board_state.grid
        opponent = 3 - player

        for dr, dc in self.DIRECTIONS:
            for r in range(size):
                for c in range(size):
                    # Kiểm tra cửa sổ 4 ô có nằm trong bàn cờ không
                    er = r + dr * 3
                    ec = c + dc * 3
                    if not (0 <= er < size and 0 <= ec < size):
                        continue

                    # Đếm quân trong cửa sổ 4 ô
                    p_count = 0  # Số quân player
                    o_count = 0  # Số quân đối thủ
                    for i in range(4):
                        cell = grid[r + dr * i][c + dc * i]
                        if cell == player:
                            p_count += 1
                        elif cell == opponent:
                            o_count += 1

                    # Chỉ tính điểm nếu cửa sổ KHÔNG bị đối thủ chặn
                    if o_count == 0 and p_count > 0:
                        score += score_table.get(p_count, 0)

        return score

    # ================================================================
    # PHƯƠNG PHÁP 2: Chain-based scanning (chuỗi liên tiếp + đầu mở)
    # ================================================================
    def _chain_score(self, board_state, player):
        """
        Quét chuỗi quân liên tiếp theo 4 hướng, tính số đầu mở.

        Ví dụ: .OOO. → count=3, open_ends=2 → 100_000 điểm
                XOOO. → count=3, open_ends=1 → 8_000 điểm
                XOOOX → count=3, open_ends=0 → 0 điểm (bị chặn cả 2)

        Dùng ma trận visited để mỗi chuỗi chỉ đếm 1 lần.

        Returns:
            int: Tổng điểm chain scanning.
        """
        score = 0
        size = board_state.size
        grid = board_state.grid

        for dr, dc in self.DIRECTIONS:
            visited = [[False] * size for _ in range(size)]
            for r in range(size):
                for c in range(size):
                    if grid[r][c] != player or visited[r][c]:
                        continue

                    # Đếm chuỗi quân liên tiếp theo hướng (dr, dc)
                    count = 0
                    nr, nc = r, c
                    while (0 <= nr < size and 0 <= nc < size
                           and grid[nr][nc] == player):
                        visited[nr][nc] = True
                        count += 1
                        nr += dr
                        nc += dc

                    # Đếm số đầu mở (ô trống ở 2 đầu chuỗi)
                    open_ends = 0
                    # Đầu trước chuỗi
                    br, bc = r - dr, c - dc
                    if 0 <= br < size and 0 <= bc < size and grid[br][bc] == 0:
                        open_ends += 1
                    # Đầu sau chuỗi
                    if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == 0:
                        open_ends += 1

                    # Tra bảng điểm
                    if count >= 4:
                        score += self.CHAIN_SCORES[4][min(open_ends, 2)]
                    elif count in self.CHAIN_SCORES:
                        score += self.CHAIN_SCORES[count].get(open_ends, 0)

        return score

    # ================================================================
    # PHÂN TÍCH THREAT (chỉ dùng cho Advanced)
    # Đếm số lượng pattern nguy hiểm: open_3, half_3, open_2
    # ================================================================
    def _analyze_threats(self, board_state, player):
        """
        Đếm số lượng các threat pattern nguy hiểm của player.

        Returns:
            dict: {'open_3': count, 'half_3': count, 'open_2': count}
        """
        threats = {'open_3': 0, 'half_3': 0, 'open_2': 0}
        size = board_state.size
        grid = board_state.grid

        for dr, dc in self.DIRECTIONS:
            visited = [[False] * size for _ in range(size)]
            for r in range(size):
                for c in range(size):
                    if grid[r][c] != player or visited[r][c]:
                        continue

                    count = 0
                    nr, nc = r, c
                    while (0 <= nr < size and 0 <= nc < size
                           and grid[nr][nc] == player):
                        visited[nr][nc] = True
                        count += 1
                        nr += dr
                        nc += dc

                    open_ends = 0
                    br, bc = r - dr, c - dc
                    if 0 <= br < size and 0 <= bc < size and grid[br][bc] == 0:
                        open_ends += 1
                    if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == 0:
                        open_ends += 1

                    if count == 3 and open_ends == 2:
                        threats['open_3'] += 1
                    elif count == 3 and open_ends == 1:
                        threats['half_3'] += 1
                    elif count == 2 and open_ends == 2:
                        threats['open_2'] += 1

        return threats

    # ================================================================
    # CENTER CONTROL (chỉ dùng cho Advanced)
    # Thưởng điểm cho quân gần trung tâm bàn cờ
    # ================================================================
    def _center_control_score(self, board_state, player, size):
        """Thưởng điểm cho quân cờ gần trung tâm bàn cờ."""
        score = 0
        center = size / 2.0
        grid = board_state.grid

        for r in range(size):
            for c in range(size):
                if grid[r][c] == 0:
                    continue
                dist = abs(r - center) + abs(c - center)
                bonus = max(0, (size - dist) * 2)
                if grid[r][c] == player:
                    score += bonus
                else:
                    score -= bonus

        return score

    # ================================================================
    # ĐÁNH GIÁ NHANH cho move ordering (không quét toàn bộ bàn cờ)
    # ================================================================
    def quick_move_score(self, board_state, row, col, player):
        """
        Đánh giá nhanh giá trị của 1 nước đi dựa trên lân cận.

        Chỉ quét 4 hướng quanh (row, col). Dùng cho move ordering
        để tăng hiệu quả cắt nhánh Alpha-Beta.
        """
        score = 0
        size = board_state.size
        grid = board_state.grid
        opponent = 3 - player

        for dr, dc in self.DIRECTIONS:
            my_count = 1
            open_ends = 0
            opp_adjacent = 0

            for sign in [1, -1]:
                for i in range(1, 5):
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
                            open_ends += 1
                            break
                    else:
                        break

            if my_count >= 4:
                score += 100_000
            elif my_count == 3:
                score += 50_000 if open_ends >= 2 else 8_000
            elif my_count == 2:
                score += 2_000 if open_ends >= 2 else 300
            else:
                score += 10 * open_ends

            if opp_adjacent > 0:
                score += opp_adjacent * 300

        center = size / 2.0
        dist = abs(row - center) + abs(col - center)
        score += max(0, int((size - dist)))

        return score


# ============================================================
# HÀM TƯƠNG THÍCH NGƯỢC
# ============================================================
_default_evaluator = CaroEvaluator(level=2)


def evaluate(board, ai_player):
    """Hàm wrapper tương thích ngược."""
    return _default_evaluator.evaluate(board, ai_player)
