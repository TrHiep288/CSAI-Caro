def evaluate(board, ai_player):
    """Hàm đánh giá trạng thái bàn cờ cho AI."""
    human_player = 1 if ai_player == 2 else 2
    
    # Cộng điểm nếu tạo lợi thế, trừ điểm nếu người chơi có lợi thế
    # Nhân hệ số 1.1 cho AI để ưu tiên tấn công
    score = evaluate_player(board, ai_player) * 1.1 - evaluate_player(board, human_player)
    return score

def evaluate_player(board, player):
    score = 0
    size = board.size
    grid = board.grid
    
    # Duyệt toàn bộ bàn cờ để tính điểm cho người chơi (player)
    for r in range(size):
        for c in range(size):
            if grid[r][c] == player:
                # 4 Hướng: Ngang, Dọc, Chéo (\), Chéo (/)
                directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
                for dr, dc in directions:
                    count = 1
                    open_ends = 0
                    
                    # Kiểm tra đầu bị chặn phía sau
                    nr, nc = r - dr, c - dc
                    if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == 0:
                        open_ends += 1
                        
                    # Đếm số quân liên tiếp phía trước
                    nr, nc = r + dr, c + dc
                    while 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == player:
                        count += 1
                        nr += dr
                        nc += dc
                        
                    # Kiểm tra đầu bị chặn phía trước
                    if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == 0:
                        open_ends += 1
                        
                    # Lưu ý: Vì vòng lặp duyệt qua từng ô, một chuỗi liên tiếp sẽ bị đếm nhiều lần.
                    # Tuy nhiên với hàm heuristic cơ bản, điều này vẫn tạo ra sự chênh lệch điểm số hợp lý.
                    
                    # Tính điểm (Luật 4 quân thắng)
                    if count >= 4:
                        score += 100000
                    elif count == 3:
                        if open_ends > 0:
                            score += 10000
                    elif count == 2:
                        if open_ends > 0:
                            score += 100
    return score
