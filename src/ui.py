def print_board(board):
    """Hiển thị bàn cờ ra console."""
    symbols = {0: '.', 1: 'X', 2: 'O'}
    
    # In chỉ số cột
    print("   " + " ".join([str(i) for i in range(board.size)]))
    
    for r in range(board.size):
        # In chỉ số hàng và các ô
        row_str = f"{r}  " + " ".join([symbols[board.grid[r][c]] for c in range(board.size)])
        print(row_str)
    print()

def get_player_move(board):
    """Nhận và kiểm tra input của người chơi (row col)."""
    while True:
        try:
            user_input = input("Nhập nước đi của bạn (row col), ví dụ '4 4': ")
            parts = user_input.strip().split()
            if len(parts) != 2:
                print("Vui lòng nhập đúng 2 số cách nhau bởi dấu cách.")
                continue
                
            row, col = int(parts[0]), int(parts[1])
            if not board.is_valid_move(row, col):
                print("Nước đi không hợp lệ (ngoài bàn cờ hoặc ô đã có người đánh). Thử lại.")
                continue
                
            return row, col
        except ValueError:
            print("Đầu vào không hợp lệ. Vui lòng nhập số.")
