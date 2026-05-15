
import time
import math
import random

from src.evaluator import CaroEvaluator 

class CaroAI:
    def __init__(self, depth=3, ai_player=2, smart_level=2, mode="alphabeta"):
        self.depth = depth
        self.ai_player = ai_player
        self.human_player = 3 - ai_player
        self.mode = mode
        self.nodes_visited = 0
        
        # Khởi tạo bộ đánh giá từ evaluator.py
        self.evaluator = CaroEvaluator(level=smart_level)

    def _get_neighbors(self, board, radius=1):
        """Lấy các ô trống nằm xung quanh những ô đã có quân cờ"""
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
                            if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == 0:
                                moves.add((nr, nc))
                                
        if not has_piece:
            return [(size // 2, size // 2)]
        return list(moves)

    def get_ordered_moves(self, board, is_maximizing):
        """Sinh và sắp xếp nước đi để tối ưu cho Alpha-Beta Pruning"""
        candidates = self._get_neighbors(board, radius=1)
        if not candidates:
            return []
            
        scored = []
        current_player = self.ai_player if is_maximizing else self.human_player
        opponent = self.human_player if is_maximizing else self.ai_player
        
        # Sử dụng đánh giá nhanh từ evaluator để sắp xếp nước đi
        for r, c in candidates:
            atk = self.evaluator.quick_move_score(board, r, c, current_player)
            dfn = self.evaluator.quick_move_score(board, r, c, opponent)
            total_score = atk + dfn
            # EARLY EXIT: Nếu thấy một nước đi mang lại điểm khổng lồ (bắt buộc thắng/chặn thua)
            # Trả về luôn nước đi này, khỏi cần đánh giá các nước khác!
            if total_score >= 100000: # Giả sử 100000 là điểm của thế cờ tạo 4 quân
                return [(r, c)]
            scored.append((total_score, (r, c)))
            
        scored.sort(key=lambda x: x[0], reverse=True)
        
        # Giới hạn lấy Top 15 nước đi tiềm năng nhất để chạy nhanh hơn trên bàn cờ 20x20
        return [move for _, move in scored[:15]]

    def _terminal_score(self, terminal_state, depth):
        """Tính điểm nếu bàn cờ đã có kết quả (thắng/hòa)"""
        state, winner = terminal_state
        if state == 'win':
            if winner == self.ai_player:
                return 1000000 + depth
            else:
                return -1000000 - depth
        return 0 # Hòa

    # 1. MINIMAX CƠ BẢN

    def minimax(self, board, depth, is_maximizing):
        self.nodes_visited += 1
        
        terminal = board.is_terminal()
        if terminal:
            return self._terminal_score(terminal, depth), None
            
        if depth == 0:
            return self.evaluator.evaluate(board, self.ai_player), None

        candidates = self.get_ordered_moves(board, is_maximizing)
        if not candidates:
            return self.evaluator.evaluate(board, self.ai_player), None

        best_move = candidates[0]

        if is_maximizing:
            max_eval = -math.inf
            for r, c in candidates:
                board.make_move(r, c, self.ai_player)
                eval_score, _ = self.minimax(board, depth - 1, False)
                board.undo_move(r, c)
                
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = (r, c)
            return max_eval, best_move
        else:
            min_eval = math.inf
            for r, c in candidates:
                board.make_move(r, c, self.human_player)
                eval_score, _ = self.minimax(board, depth - 1, True)
                board.undo_move(r, c)
                
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = (r, c)
            return min_eval, best_move

    # 2. ALPHA-BETA PRUNING

    def alphabeta(self, board, depth, alpha, beta, is_maximizing):
        self.nodes_visited += 1
        
        terminal = board.is_terminal()
        if terminal:
            return self._terminal_score(terminal, depth), None
            
        if depth == 0:
            return self.evaluator.evaluate(board, self.ai_player), None

        candidates = self.get_ordered_moves(board, is_maximizing)
        if not candidates:
            return self.evaluator.evaluate(board, self.ai_player), None

        best_move = candidates[0]

        if is_maximizing:
            max_eval = -math.inf
            for r, c in candidates:
                board.make_move(r, c, self.ai_player)
                eval_score, _ = self.alphabeta(board, depth - 1, alpha, beta, False)
                board.undo_move(r, c)
                
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = (r, c)
                alpha = max(alpha, eval_score)
                if beta <= alpha: break # Cắt nhánh
            return max_eval, best_move
        else:
            min_eval = math.inf
            for r, c in candidates:
                board.make_move(r, c, self.human_player)
                eval_score, _ = self.alphabeta(board, depth - 1, alpha, beta, True)
                board.undo_move(r, c)
                
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = (r, c)
                beta = min(beta, eval_score)
                if beta <= alpha: break # Cắt nhánh
            return min_eval, best_move

    def get_best_move(self, board):
        start_time = time.time()
        self.nodes_visited = 0
        
        # 1. Phản xạ: Kiểm tra xem có nước nào giúp AI thắng ngay lập tức không?
        for r, c in self._get_neighbors(board, radius=1):
            board.make_move(r, c, self.ai_player)
            term = board.is_terminal()
            if term and term[0] == 'win':
                board.undo_move(r, c)
                return (r, c), 1000000, 1, time.time() - start_time
            board.undo_move(r, c)

        # 2. Phản xạ: Kiểm tra xem đối thủ có sắp thắng không để chặn lại ngay
        for r, c in self._get_neighbors(board, radius=1):
            board.make_move(r, c, self.human_player)
            term = board.is_terminal()
            if term and term[0] == 'win':
                board.undo_move(r, c)
                return (r, c), -1000000, 1, time.time() - start_time
            board.undo_move(r, c)

        # 3. Nếu không có nguy hiểm cấp bách, mới bắt đầu suy nghĩ sâu
        if self.mode == "alphabeta":
            score, move = self.alphabeta(board, self.depth, -math.inf, math.inf, True)
        else:
            score, move = self.minimax(board, self.depth, True)
            
        exec_time = time.time() - start_time
        return move, score, self.nodes_visited, exec_time
# CẤU HÌNH VÀ WRAPPER CHO GIAO DIỆN (GUI)

DIFFICULTY_CONFIG = {
    "EASY": {"depth": 2, "algorithm": "minimax", "smart_level": 0},
    "MEDIUM": {"depth": 3, "algorithm": "alpha_beta", "smart_level": 1},
    "HARD": {"depth": 4, "algorithm": "alpha_beta", "smart_level": 2},
}

class AIPlayer:
    """Lớp giao tiếp với GUI của bạn"""
    def __init__(self, difficulty="MEDIUM", algorithm=None, depth=None):
        config = DIFFICULTY_CONFIG.get(difficulty, DIFFICULTY_CONFIG["MEDIUM"])
        self.algorithm = algorithm if algorithm else config["algorithm"]
        self.depth = depth if depth else config["depth"]
        self.smart_level = config["smart_level"]
        self.difficulty = difficulty
        self.algorithm_display = "Alpha-Beta Pruning" if self.algorithm == "alpha_beta" else "Minimax"
        self.last_result = None

    def get_best_move(self, board, player):
        mode = "alphabeta" if self.algorithm == "alpha_beta" else "minimax"
        ai = CaroAI(depth=self.depth, ai_player=player, smart_level=self.smart_level, mode=mode)
        
        best_move, score, nodes, exec_time = ai.get_best_move(board)
        
        self.last_result = {
            'score': score,
            'nodes_visited': nodes,
            'execution_time': exec_time
        }
        
        print(f"[AI-{self.difficulty}] Algo={self.algorithm} | Depth={self.depth} | Move={best_move} | Nodes={nodes} | Time={exec_time:.3f}s")
        return best_move