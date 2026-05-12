# -*- coding: utf-8 -*-
"""
ai.py - Thuật toán tìm kiếm AI cho game Caro 20x20.

Hai thuật toán chính:
  Level 1: Minimax cơ bản (depth-limited, không cắt nhánh)
  Level 2: Alpha-Beta Pruning (cắt nhánh thông minh)

Độ khó:
  - EASY:   depth=2, Minimax,     heuristic đơn giản
  - MEDIUM: depth=3, Alpha-Beta,  heuristic trung bình
  - HARD:   depth=4, Alpha-Beta + Zobrist + Transposition Table

Output: Thuật toán, Depth, Nước đi, Score, Nodes visited, Thời gian.
Môn: Cơ sở Trí tuệ nhân tạo
"""

import time
import random
from src.evaluator import CaroEvaluator


# ============================================================
# ZOBRIST HASHING - Tạo hash nhanh O(1) cho mỗi nước đi
# ============================================================
class ZobristHasher:
    """Zobrist Hashing cho bàn cờ Caro. Dùng XOR incremental."""

    def __init__(self, board_size=20):
        self.board_size = board_size
        random.seed(42)
        self.table = [
            [[random.getrandbits(64) for _ in range(3)]
             for _ in range(board_size)]
            for _ in range(board_size)
        ]
        random.seed()

    def compute_hash(self, board):
        """Tính hash toàn bộ bàn cờ từ đầu."""
        h = 0
        for r in range(self.board_size):
            for c in range(self.board_size):
                piece = board.grid[r][c]
                if piece != 0:
                    h ^= self.table[r][c][piece]
        return h

    def update_hash(self, h, row, col, player):
        """Cập nhật hash khi thêm/bỏ quân (XOR toggle)."""
        return h ^ self.table[row][col][player]


# ============================================================
# TRANSPOSITION TABLE - Cache kết quả tìm kiếm
# ============================================================
class TranspositionTable:
    """
    Bảng chuyển vị cache kết quả.
    Mỗi entry: (depth, score, flag, best_move)
    flag: 'exact', 'lower', 'upper'
    """

    def __init__(self, max_size=500_000):
        self.table = {}
        self.max_size = max_size
        self.hits = 0
        self.misses = 0

    def lookup(self, zobrist_hash, depth, alpha, beta):
        entry = self.table.get(zobrist_hash)
        if entry is None:
            self.misses += 1
            return None
        e_depth, e_score, e_flag, e_move = entry
        if e_depth >= depth:
            if e_flag == 'exact':
                self.hits += 1
                return (e_score, e_move)
            elif e_flag == 'lower' and e_score >= beta:
                self.hits += 1
                return (e_score, e_move)
            elif e_flag == 'upper' and e_score <= alpha:
                self.hits += 1
                return (e_score, e_move)
        self.misses += 1
        return None

    def store(self, zobrist_hash, depth, score, flag, best_move):
        existing = self.table.get(zobrist_hash)
        if existing and existing[0] > depth:
            return
        if len(self.table) >= self.max_size:
            keys = list(self.table.keys())
            for k in keys[:len(keys) // 5]:
                del self.table[k]
        self.table[zobrist_hash] = (depth, score, flag, best_move)

    def clear(self):
        self.table.clear()
        self.hits = 0
        self.misses = 0


# ============================================================
# CARO AI - LỚP CHÍNH
# ============================================================
class CaroAI:
    """
    Lớp AI cho game Caro: Minimax và Alpha-Beta Pruning.

    Attributes:
        depth: Giới hạn độ sâu tìm kiếm.
        ai_player: Quân AI (2=O, MAX).
        human_player: Quân người (1=X, MIN).
        smart_level: 0=Dễ, 1=Vừa, 2=Khó.
        mode: "minimax" hoặc "alphabeta" - chọn thuật toán.
    """

    WIN_SCORE = 1_000_000
    DRAW_SCORE = 0

    def __init__(self, depth=3, ai_player=2, smart_level=2,
                 max_candidates=15, search_radius=1,
                 use_transposition=False, mode="alphabeta"):
        """
        Khởi tạo CaroAI.

        Args:
            depth: Độ sâu tìm kiếm.
            ai_player: Quân AI (1 hoặc 2).
            smart_level: Mức độ thông minh (0=Dễ, 1=Vừa, 2=Khó).
            max_candidates: Số nước đi ứng viên tối đa.
            search_radius: Bán kính tìm kiếm xung quanh quân cờ.
            use_transposition: Có dùng Transposition Table hay không.
            mode: "minimax" hoặc "alphabeta" - chọn thuật toán.
        """
        self.depth = depth
        self.evaluator = CaroEvaluator(level=smart_level)
        self.ai_player = ai_player
        self.human_player = 3 - ai_player
        self.smart_level = smart_level
        self.max_candidates = max_candidates
        self.search_radius = search_radius
        self.use_transposition = use_transposition
        self.mode = mode if mode in ["minimax", "alphabeta"] else "alphabeta"
        self._zobrist = None
        self._tt = None
        self._current_hash = 0
        if self.use_transposition:
            self._zobrist = ZobristHasher(board_size=20)
            self._tt = TranspositionTable()

    # ================================================================
    # SINH ỨNG VIÊN (CANDIDATE GENERATION)
    # ================================================================

    def _get_neighbors(self, board, radius):
        """Lấy ô trống trong bán kính radius quanh quân cờ."""
        moves = set()
        has_piece = False
        size = board.size
        grid = board.grid
        for r in range(size):
            for c in range(size):
                if grid[r][c] != 0:
                    has_piece = True
                    for dr in range(-radius, radius + 1):
                        for dc in range(-radius, radius + 1):
                            if dr == 0 and dc == 0:
                                continue
                            nr, nc = r + dr, c + dc
                            if (0 <= nr < size and 0 <= nc < size
                                    and grid[nr][nc] == 0):
                                moves.add((nr, nc))
        if not has_piece:
            return [(size // 2, size // 2)]
        return list(moves)

    def _get_candidates_easy(self, board, is_maximizing):
        """Easy: không phát hiện thắng/chặn, xáo ngẫu nhiên."""
        candidates = board.get_valid_moves()
        if not candidates:
            return []
        random.shuffle(candidates)
        return candidates[:self.max_candidates]

    def _get_candidates_medium(self, board, is_maximizing):
        """Medium: phát hiện thắng + chặn, sắp xếp heuristic."""
        candidates = board.get_valid_moves()
        if not candidates:
            return []
        current_player = self.ai_player if is_maximizing else self.human_player
        opponent = self.human_player if is_maximizing else self.ai_player

        # Nước thắng ngay
        for move in candidates:
            r, c = move
            board.make_move(r, c, current_player)
            won = board.check_winner(current_player)
            board.undo_move(r, c)
            if won:
                return [move]

        # Nước chặn
        for move in candidates:
            r, c = move
            board.make_move(r, c, opponent)
            won = board.check_winner(opponent)
            board.undo_move(r, c)
            if won:
                return [move]

        # Sắp xếp theo quick_move_score
        scored = []
        for move in candidates:
            r, c = move
            atk = self.evaluator.quick_move_score(board, r, c, current_player)
            dfn = self.evaluator.quick_move_score(board, r, c, opponent)
            scored.append((atk + dfn * 0.8, move))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [move for _, move in scored[:self.max_candidates]]

    def _get_candidates_hard(self, board, is_maximizing):
        """Hard: phát hiện thắng + TẤT CẢ chặn, heuristic nâng cao."""
        candidates = self._get_neighbors(board, self.search_radius)
        if not candidates:
            return []
        current_player = self.ai_player if is_maximizing else self.human_player
        opponent = self.human_player if is_maximizing else self.ai_player

        for move in candidates:
            r, c = move
            board.make_move(r, c, current_player)
            won = board.check_winner(current_player)
            board.undo_move(r, c)
            if won:
                return [move]

        must_block = []
        for move in candidates:
            r, c = move
            board.make_move(r, c, opponent)
            won = board.check_winner(opponent)
            board.undo_move(r, c)
            if won:
                must_block.append(move)
        if must_block:
            return must_block

        scored = []
        for move in candidates:
            r, c = move
            atk = self.evaluator.quick_move_score(board, r, c, current_player)
            dfn = self.evaluator.quick_move_score(board, r, c, opponent)
            scored.append((atk + dfn * 1.0, move))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [move for _, move in scored[:self.max_candidates]]

    def _get_ordered_candidates(self, board, is_maximizing):
        """Dispatch theo smart_level."""
        if self.smart_level == 0:
            return self._get_candidates_easy(board, is_maximizing)
        elif self.smart_level == 1:
            return self._get_candidates_medium(board, is_maximizing)
        else:
            return self._get_candidates_hard(board, is_maximizing)

    # ================================================================
    # 1. MINIMAX CƠ BẢN (Level 1 - không cắt nhánh)
    # ================================================================

    def minimax(self, board, depth, is_maximizing):
        """
        Thuật toán Minimax cơ bản với giới hạn độ sâu.

        - MAX (AI=O) cố gắng tối đa hóa điểm.
        - MIN (Người=X) cố gắng tối thiểu hóa điểm.

        Returns:
            tuple: (best_move, score, nodes_visited, execution_time)
        """
        start_time = time.time()
        self._nodes_visited = 0

        best_score, best_move = self._minimax_recursive(
            board, depth, is_maximizing
        )

        return (
            best_move,
            best_score,
            self._nodes_visited,
            round(time.time() - start_time, 4),
        )

    def _minimax_recursive(self, board, depth, is_maximizing):
        """Hàm đệ quy Minimax."""
        self._nodes_visited += 1

        # Kiểm tra trạng thái kết thúc
        terminal = board.is_terminal()
        if terminal:
            return self._terminal_score(terminal, depth), None

        # Đạt giới hạn độ sâu → đánh giá heuristic
        if depth == 0:
            return self.evaluator.evaluate(board, self.ai_player), None

        candidates = self._get_ordered_candidates(board, is_maximizing)
        if not candidates:
            return self.evaluator.evaluate(board, self.ai_player), None

        best_move = candidates[0]

        if is_maximizing:
            # MAX (AI) chọn nước có điểm CAO nhất
            max_eval = float('-inf')
            for move in candidates:
                r, c = move
                board.make_move(r, c, self.ai_player)
                eval_score, _ = self._minimax_recursive(board, depth - 1, False)
                board.undo_move(r, c)
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
            return max_eval, best_move
        else:
            # MIN (Người) chọn nước có điểm THẤP nhất
            min_eval = float('inf')
            for move in candidates:
                r, c = move
                board.make_move(r, c, self.human_player)
                eval_score, _ = self._minimax_recursive(board, depth - 1, True)
                board.undo_move(r, c)
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
            return min_eval, best_move

    # ================================================================
    # 2. ALPHA-BETA PRUNING (Level 2 - cắt nhánh)
    # ================================================================

    def alpha_beta(self, board, depth, alpha, beta, is_maximizing):
        """
        Minimax cải tiến với Alpha-Beta Pruning.

        Alpha = giá trị tốt nhất mà MAX đã tìm được (cận dưới).
        Beta  = giá trị tốt nhất mà MIN đã tìm được (cận trên).
        Khi alpha >= beta → cắt nhánh (prune).

        Returns:
            tuple: (best_move, score, nodes_visited, execution_time)
        """
        start_time = time.time()
        self._nodes_visited = 0

        if self.use_transposition and self._zobrist:
            self._current_hash = self._zobrist.compute_hash(board)
            self._tt.clear()

        best_score, best_move = self._alpha_beta_recursive(
            board, depth, alpha, beta, is_maximizing
        )

        return (
            best_move,
            best_score,
            self._nodes_visited,
            round(time.time() - start_time, 4),
        )

    def _alpha_beta_recursive(self, board, depth, alpha, beta, is_maximizing):
        """Hàm đệ quy Alpha-Beta Pruning."""
        self._nodes_visited += 1

        # Tra cứu Transposition Table
        if self.use_transposition and self._tt:
            tt_result = self._tt.lookup(self._current_hash, depth, alpha, beta)
            if tt_result is not None:
                return tt_result

        terminal = board.is_terminal()
        if terminal:
            return self._terminal_score(terminal, depth), None

        if depth == 0:
            return self.evaluator.evaluate(board, self.ai_player), None

        candidates = self._get_ordered_candidates(board, is_maximizing)
        if not candidates:
            return self.evaluator.evaluate(board, self.ai_player), None

        best_move = candidates[0]
        original_alpha = alpha

        if is_maximizing:
            max_eval = float('-inf')
            for move in candidates:
                r, c = move
                board.make_move(r, c, self.ai_player)
                if self.use_transposition and self._zobrist:
                    self._current_hash = self._zobrist.update_hash(
                        self._current_hash, r, c, self.ai_player)

                eval_score, _ = self._alpha_beta_recursive(
                    board, depth - 1, alpha, beta, False)

                if self.use_transposition and self._zobrist:
                    self._current_hash = self._zobrist.update_hash(
                        self._current_hash, r, c, self.ai_player)
                board.undo_move(r, c)

                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Beta cutoff - cắt nhánh!

            if self.use_transposition and self._tt:
                if max_eval <= original_alpha:
                    flag = 'upper'
                elif max_eval >= beta:
                    flag = 'lower'
                else:
                    flag = 'exact'
                self._tt.store(self._current_hash, depth, max_eval, flag, best_move)
            return max_eval, best_move
        else:
            min_eval = float('inf')
            for move in candidates:
                r, c = move
                board.make_move(r, c, self.human_player)
                if self.use_transposition and self._zobrist:
                    self._current_hash = self._zobrist.update_hash(
                        self._current_hash, r, c, self.human_player)

                eval_score, _ = self._alpha_beta_recursive(
                    board, depth - 1, alpha, beta, True)

                if self.use_transposition and self._zobrist:
                    self._current_hash = self._zobrist.update_hash(
                        self._current_hash, r, c, self.human_player)
                board.undo_move(r, c)

                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # Alpha cutoff - cắt nhánh!

            if self.use_transposition and self._tt:
                if min_eval >= beta:
                    flag = 'lower'
                elif min_eval <= alpha:
                    flag = 'upper'
                else:
                    flag = 'exact'
                self._tt.store(self._current_hash, depth, min_eval, flag, best_move)
            return min_eval, best_move

    # ================================================================
    # UTILITY
    # ================================================================

    def _terminal_score(self, terminal_state, depth):
        """Tính điểm terminal. Thắng sớm → điểm cao hơn."""
        state, winner = terminal_state
        if state == 'win':
            if winner == self.ai_player:
                return self.WIN_SCORE + depth
            else:
                return -self.WIN_SCORE - depth
        return self.DRAW_SCORE

    def get_best_move_minimax(self, board):
        """
        Tìm nước đi tốt nhất bằng Minimax.

        In ra báo cáo đầy đủ: Thuật toán, Depth, Nước đi, Score,
        Nodes visited, Thời gian.

        Returns:
            tuple: (best_move, score, nodes_visited, execution_time)
        """
        best_move, score, nodes_visited, execution_time = self.minimax(board, self.depth, True)

        # In báo cáo kết quả
        print(f"┌─────────────────────────────────────────┐")
        print(f"│ Thuật toán  : Minimax (không cắt nhánh) │")
        print(f"│ Độ sâu      : {self.depth:<25} │")
        print(f"│ Nước đi     : {str(best_move):<25} │")
        print(f"│ Điểm (Score): {score:<25} │")
        print(f"│ Nodes visited: {nodes_visited:<24} │")
        print(f"│ Thời gian   : {execution_time:.4f}s{' '*19} │")
        print(f"└─────────────────────────────────────────┘")

        return (best_move, score, nodes_visited, execution_time)

    def get_best_move_alpha_beta(self, board):
        """
        Tìm nước đi tốt nhất bằng Alpha-Beta Pruning.

        In ra báo cáo đầy đủ.

        Returns:
            tuple: (best_move, score, nodes_visited, execution_time)
        """
        best_move, score, nodes_visited, execution_time = self.alpha_beta(
            board, self.depth, float('-inf'), float('inf'), True)

        print(f"┌─────────────────────────────────────────┐")
        print(f"│ Thuật toán  : Alpha-Beta Pruning        │")
        print(f"│ Độ sâu      : {self.depth:<25} │")
        print(f"│ Nước đi     : {str(best_move):<25} │")
        print(f"│ Điểm (Score): {score:<25} │")
        print(f"│ Nodes visited: {nodes_visited:<24} │")
        print(f"│ Thời gian   : {execution_time:.4f}s{' '*19} │")
        print(f"└─────────────────────────────────────────┘")

        return (best_move, score, nodes_visited, execution_time)

    # ================================================================
    # CHỌN THUẬT TOÁN DỰA TRÊN MODE
    # ================================================================

    def get_best_move(self, board):
        """
        Tìm nước đi tốt nhất dựa trên mode được chọn.

        Returns:
            tuple: (best_move, score, nodes_visited, execution_time)
        """
        if self.mode == "minimax":
            return self.get_best_move_minimax(board)
        else:  # "alphabeta"
            return self.get_best_move_alpha_beta(board)

    # ================================================================
    # SO SÁNH CẢ 2 THUẬT TOÁN
    # ================================================================

    def compare_algorithms(self, board):
        """
        Chạy cả 2 thuật toán (Minimax và Alpha-Beta) trên cùng bàn cờ
        với cùng độ sâu và đánh giá heuristic. Trả về kết quả so sánh.

        Returns:
            dict: {
                'minimax': {
                    'best_move': tuple,
                    'score': int,
                    'nodes_visited': int,
                    'execution_time': float
                },
                'alphabeta': {
                    'best_move': tuple,
                    'score': int,
                    'nodes_visited': int,
                    'execution_time': float
                },
                'analysis': {
                    'nodes_reduction': float (% máy giảm được),
                    'speedup': float (lần nhanh hơn),
                    'moves_agree': bool (cả 2 chọn cùng nước đi)
                }
            }
        """
        print("\n" + "="*70)
        print("SO SÁNH THUẬT TOÁN MINIMAX vs ALPHA-BETA PRUNING")
        print("="*70)
        print(f"Độ sâu: {self.depth} | Bàn cờ trạng thái: {board.size}x{board.size}\n")

        # Chạy Minimax
        print("─ MINIMAX (không cắt nhánh):")
        mm_move, mm_score, mm_nodes, mm_time = self.get_best_move_minimax(board)

        # Chạy Alpha-Beta
        print("\n─ ALPHA-BETA PRUNING:")
        ab_move, ab_score, ab_nodes, ab_time = self.get_best_move_alpha_beta(board)

        # Tính toán phân tích
        nodes_reduction = ((mm_nodes - ab_nodes) / mm_nodes * 100) if mm_nodes > 0 else 0
        speedup = (mm_time / ab_time) if ab_time > 0 else 0
        moves_agree = (mm_move == ab_move)

        # In báo cáo so sánh
        print("\n" + "─"*70)
        print("PHÂN TÍCH SO SÁNH")
        print("─"*70)
        print(f"Minimax    → Nodes: {mm_nodes:>8} | Time: {mm_time:>8.4f}s | Move: {mm_move}")
        print(f"Alpha-Beta → Nodes: {ab_nodes:>8} | Time: {ab_time:>8.4f}s | Move: {ab_move}")
        print(f"\n✓ Nodes reduction: {nodes_reduction:>6.2f}% (Alpha-Beta xét ít hơn)")
        print(f"✓ Speedup factor: {speedup:>6.2f}x (Alpha-Beta nhanh hơn)")
        print(f"✓ Moves agree: {'YES' if moves_agree else 'NO'} "
              f"(cả 2 đều chọn nước {'giống nhau' if moves_agree else 'khác nhau'})")
        print("="*70 + "\n")

        return {
            'minimax': {
                'best_move': mm_move,
                'score': mm_score,
                'nodes_visited': mm_nodes,
                'execution_time': mm_time,
            },
            'alphabeta': {
                'best_move': ab_move,
                'score': ab_score,
                'nodes_visited': ab_nodes,
                'execution_time': ab_time,
            },
            'analysis': {
                'nodes_reduction_percent': round(nodes_reduction, 2),
                'speedup_factor': round(speedup, 2),
                'moves_agree': moves_agree,
            }
        }


# ============================================================
# CẤU HÌNH ĐỘ KHÓ (DIFFICULTY CONFIG)
# Easy=depth 2, Medium=depth 3, Hard=depth 4
# ============================================================

DIFFICULTY_CONFIG = {
    "EASY": {
        "depth": 2,
        "algorithm": "minimax",
        "smart_level": 0,
        "max_candidates": 8,
        "search_radius": 1,
        "use_transposition": False,
        "randomize_top_n": 3,
    },
    "MEDIUM": {
        "depth": 3,
        "algorithm": "alpha_beta",
        "smart_level": 1,
        "max_candidates": 12,
        "search_radius": 1,
        "use_transposition": False,
        "randomize_top_n": 1,
    },
    "HARD": {
        "depth": 4,
        "algorithm": "alpha_beta",
        "smart_level": 2,
        "max_candidates": 18,
        "search_radius": 2,
        "use_transposition": True,
        "randomize_top_n": 1,
    },
}


# ============================================================
# AI PLAYER WRAPPER (dùng bởi GUI)
# ============================================================
class AIPlayer:
    """
    Wrapper cho CaroAI, được sử dụng bởi GUI.

    Hỗ trợ 2 cách khởi tạo:
      1. Theo difficulty: AIPlayer(difficulty="HARD")
      2. Theo tham số trực tiếp: AIPlayer(algorithm="alpha_beta", depth=4)

    Khi algorithm và depth được truyền trực tiếp, chúng sẽ GHI ĐÈ
    giá trị mặc định từ DIFFICULTY_CONFIG.
    """

    # Tên hiển thị cho thuật toán (dùng trên GUI)
    ALGORITHM_DISPLAY = {
        "minimax": "Minimax",
        "alpha_beta": "Alpha-Beta Pruning",
    }

    # Tên hiển thị cho độ khó
    DIFFICULTY_DISPLAY = {
        "EASY": "Dễ (Depth 2)",
        "MEDIUM": "Vừa (Depth 3)",
        "HARD": "Khó (Depth 4)",
    }

    def __init__(self, difficulty="MEDIUM", algorithm=None, depth=None):
        """
        Khởi tạo AIPlayer.

        Args:
            difficulty (str): "EASY", "MEDIUM", hoặc "HARD".
            algorithm (str|None): "minimax" hoặc "alpha_beta".
                Nếu truyền → ghi đè giá trị từ difficulty config.
            depth (int|None): Độ sâu tìm kiếm (2, 3, hoặc 4).
                Nếu truyền → ghi đè giá trị từ difficulty config.
        """
        config = DIFFICULTY_CONFIG.get(difficulty, DIFFICULTY_CONFIG["MEDIUM"])

        # Lấy giá trị mặc định từ config
        self.algorithm = config["algorithm"]
        self.depth = config["depth"]
        self.smart_level = config["smart_level"]
        self.max_candidates = config["max_candidates"]
        self.search_radius = config["search_radius"]
        self.use_transposition = config["use_transposition"]
        self.randomize_top_n = config["randomize_top_n"]
        self.difficulty = difficulty

        # GHI ĐÈ nếu người dùng truyền trực tiếp algorithm / depth
        if algorithm is not None:
            self.algorithm = algorithm
        if depth is not None:
            self.depth = depth

        # Tên thuật toán để hiển thị trên GUI
        self.algorithm_display = self.ALGORITHM_DISPLAY.get(
            self.algorithm, self.algorithm
        )
        self.difficulty_display = self.DIFFICULTY_DISPLAY.get(
            self.difficulty, self.difficulty
        )

        # Lưu kết quả cuối cùng (để GUI truy xuất)
        self.last_result = None

    def get_best_move(self, board, player):
        """
        Tìm nước đi tốt nhất dựa trên thuật toán được chọn.

        In ra console đầy đủ thông số thực nghiệm:
          - Thuật toán đang dùng
          - Độ sâu tìm kiếm
          - Nước đi được chọn (hàng, cột)
          - Giá trị đánh giá (Score)
          - Tổng số trạng thái đã xét (Nodes visited)
          - Thời gian chạy (giây)

        Args:
            board: Đối tượng Board.
            player (int): Quân của AI (thường là 2=O).

        Returns:
            tuple | None: Tọa độ (row, col) hoặc None.
        """
        ai = CaroAI(
            depth=self.depth, ai_player=player,
            smart_level=self.smart_level,
            max_candidates=self.max_candidates,
            search_radius=self.search_radius,
            use_transposition=self.use_transposition,
            mode="minimax" if self.algorithm == "minimax" else "alphabeta",
        )

        # Gọi thuật toán được chọn thông qua mode
        best_move, score, nodes, exec_time = ai.get_best_move(board)

        # In báo cáo tóm tắt
        report = (
            f"[AI-{self.difficulty}] "
            f"Algo={self.algorithm_display}  "
            f"Depth={self.depth}  "
            f"Move={best_move}  Score={score:>10}  "
            f"Nodes={nodes:>6}  Time={exec_time:.3f}s"
        )
        print(report)

        # Lưu kết quả để GUI có thể truy xuất (dict format)
        self.last_result = {
            'best_move': best_move,
            'score': score,
            'nodes_visited': nodes,
            'execution_time': exec_time,
        }

        # Easy mode: chọn random trong top N (làm AI yếu hơn)
        if self.randomize_top_n > 1 and self.algorithm == 'minimax':
            top_moves = self._get_top_moves(ai, board, player)
            if top_moves:
                chosen = random.choice(top_moves)
                print(f"[AI-EASY] Random chọn từ top {len(top_moves)}: {chosen}")
                return chosen

        return best_move

    def _get_top_moves(self, ai, board, player):
        """Lấy top N nước đi tốt nhất cho Easy mode."""
        candidates = board.get_valid_moves()
        if not candidates:
            return []
        scored = []
        for move in candidates:
            r, c = move
            atk = ai.evaluator.quick_move_score(board, r, c, player)
            dfn = ai.evaluator.quick_move_score(board, r, c, 3 - player)
            scored.append((atk + dfn, move))
        scored.sort(key=lambda x: x[0], reverse=True)
        n = min(self.randomize_top_n, len(scored))
        return [move for _, move in scored[:n]]

    def minimax(self, board, depth, alpha, beta, is_maximizing, ai_player):
        """Wrapper tương thích ngược."""
        ai = CaroAI(depth=depth, ai_player=ai_player, smart_level=2)
        _, score = ai._alpha_beta_recursive(
            board, depth, alpha, beta, is_maximizing)
        return score
