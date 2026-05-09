from src.evaluator import evaluate

class AIPlayer:
    def __init__(self, depth=3):
        self.depth = depth


    def get_best_move(self, board, player):
        best_score = float('-inf')
        best_move = None
        
        candidates = board.get_valid_moves()
        if not candidates:
            return None
            
        alpha = float('-inf')
        beta = float('inf')
        
        for move in candidates:
            r, c = move
            board.make_move(r, c, player)
            score = self.minimax(board, self.depth - 1, alpha, beta, False, player)
            board.undo_move(r, c)
            
            if score > best_score:
                best_score = score
                best_move = move
                
            alpha = max(alpha, best_score)
                
        return best_move

    def minimax(self, board, depth, alpha, beta, is_maximizing, ai_player):
        human_player = 1 if ai_player == 2 else 2
        
        terminal = board.is_terminal()
        if terminal:
            state, winner = terminal
            if state == 'win':
                if winner == ai_player:
                    return 1000000 + depth # Thắng càng sớm càng tốt
                else:
                    return -1000000 - depth
            elif state == 'draw':
                return 0
                
        if depth == 0:
            return evaluate(board, ai_player)
            
        candidates = board.get_valid_moves()
        
        if is_maximizing:
            max_eval = float('-inf')
            for move in candidates:
                r, c = move
                board.make_move(r, c, ai_player)
                eval = self.minimax(board, depth - 1, alpha, beta, False, ai_player)
                board.undo_move(r, c)
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move in candidates:
                r, c = move
                board.make_move(r, c, human_player)
                eval = self.minimax(board, depth - 1, alpha, beta, True, ai_player)
                board.undo_move(r, c)
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return min_eval
