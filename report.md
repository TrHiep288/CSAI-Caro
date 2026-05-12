# BÁO CÁO ĐỀ TÀI: CƠ SỞ TRÍ TUỆ NHÂN TẠO - GAME CỜ CARO

**Môn học:** Cơ Sở Trí Tuệ Nhân Tạo (CSAI)  
**Kỳ thực hành:** Học kỳ 2, Năm học 2024-2025  
**Đề tài:** Cài đặt và so sánh thuật toán Minimax và Alpha-Beta Pruning cho game Cơ Caro

---

## 1. MÔ TẢ BÀI TOÁN CỜ CARO

### 1.1 Giới thiệu chung

Cờ Caro (Gomoku) là trò chơi truyền thống có nguồn gốc từ Nhật Bản. Trò chơi diễn ra trên bàn cờ 20×20 ô giữa hai người chơi. Người chơi lần lượt đặt quân của mình lên bàn cờ, người nào tạo được 4 quân liên tiếp (ngang, dọc, chéo) sẽ thắng.

### 1.2 Đặc điểm của bài toán

**Bàn cờ:**
- Kích thước: 20 hàng × 20 cột (tổng 400 ô)
- Mỗi ô có ba trạng thái: trống (0), quân X (1), quân O (2)
- Bàn cờ ban đầu hoàn toàn trống

**Luật chơi:**
- Hai người chơi lần lượt đặt quân lên ô trống
- Người chơi 1: dùng ký hiệu **X** (MIN trong Minimax)
- Người chơi 2: dùng ký hiệu **O** (MAX - AI/máy)
- Nước đầu tiên được đặt ở vị trí giữa bàn cờ (10, 10)

**Điều kiện thắng:**
- Tạo được 4 quân liên tiếp theo một trong bốn hướng:
  - Ngang: cùng hàng, cột liên tiếp
  - Dọc: cùng cột, hàng liên tiếp
  - Chéo xuống (\): hàng và cột cùng tăng
  - Chéo lên (/): hàng tăng, cột giảm

**Lưu ý quan trọng:**
- Không áp dụng luật "chặn hai đầu": chỉ cần 4 quân liên tiếp là thắng
- Ví dụ: mẫu `XOOOX` vẫn tính thắng vì có 4 quân `OOOO` liên tiếp
- Không có "cấm ba" hay "cấm bốn"

**Điều kiện hòa:**
- Bàn cờ đầy đủ (400 ô) mà không ai thắng

### 1.3 Đặc tính của bài toán

Cờ Caro là bài toán **game tree search** điển hình trong AI:

1. **Thông tin đầy đủ (Perfect Information):** Cả hai người chơi đều thấy toàn bộ trạng thái bàn cờ

2. **Xác định (Deterministic):** Không có yếu tố ngẫu nhiên, kết quả hoàn toàn phụ thuộc vào nước đi

3. **Không gian trạng thái rất lớn:** 
   - Số trạng thái có thể: ~3^400 (mỗi ô có 3 trạng thái)
   - Không thể liệt kê hết, cần tìm kiếm thông minh

4. **Độ sâu tìm kiếm cao:**
   - Trung bình: 20-30 nước cho một trận đấu
   - Cần tìm kiếm từ 4-8 nước tương lai để chơi tốt

5. **Branching Factor (số nhánh trung bình):** 30-50
   - Tăng dần theo số nước đi
   - Ảnh hưởng lớn đến độ phức tạp tìm kiếm

### 1.4 Tại sao chọn Minimax và Alpha-Beta?

Cờ Caro là bài toán lý tưởng để học về **game tree search algorithms**:

1. **Minimax:**
   - Thuật toán cơ bản, dễ hiểu
   - Đảm bảo tìm ra nước đi tối ưu
   - Nhưng chậm vì phải xét tất cả nhánh

2. **Alpha-Beta Pruning:**
   - Tối ưu hóa Minimax bằng cắt nhánh
   - Giảm 80-95% số nodes cần xét
   - Tối ưu hơn 10-20 lần nhưng vẫn chính xác

3. **Hàm đánh giá heuristic:**
   - Rất quan trọng cho AI mạnh
   - Cần đánh giá đúng độ "tốt" của trạng thái bàn cờ
   - Có thể thiết kế nhiều level từ đơn giản đến nâng cao

---

## 2. LUẬT CHƠI VÀ ĐIỀU KIỆN THẮNG

### 2.1 Khởi đầu trò chơi

**Bàn cờ ban đầu:**
- Kích thước: 20 hàng × 20 cột (tổng 400 ô)
- Trạng thái: Toàn bộ 400 ô đều trống
- Không có quân nào được đặt sẵn

**Nước đầu tiên:**
- Nước đầu tiên luôn được đặt ở vị trí **giữa bàn cờ (10, 10)**
- Người chơi X đặt nước đầu tiên
- Sau đó, hai người chơi lần lượt đặt quân

**Người chơi:**
- **Người chơi 1:** Ký hiệu X (tương ứng giá trị 1 trong code)
  - Đại diện cho người chơi thực (hoặc AI thứ 2)
  - Trong Minimax: đóng vai trò MIN node
  
- **Người chơi 2:** Ký hiệu O (tương ứng giá trị 2 trong code)
  - Đại diện cho AI máy tính
  - Trong Minimax: đóng vai trò MAX node

### 2.2 Quy tắc cơ bản trong quá trình chơi

**Nước đi hợp lệ:**
- Mỗi nước đi phải đặt quân vào **một ô trống** chưa có quân nào
- Không được đặt quân vào ô đã có quân của mình hoặc đối thủ
- Nước đi phải nằm trong phạm vi bàn cờ 20×20

**Thứ tự chơi:**
- Hai người chơi **lần lượt** đặt quân
- Mỗi lượt, một người chơi đặt **đúng 1 quân**
- Không được bỏ lượt (bắt buộc phải đặt quân nếu còn ô trống)

**Lịch sử nước đi:**
- Chương trình có thể hoàn tác nước đi (undo move) để quay lại trạng thái trước đó
- Điều này rất quan trọng cho thuật toán Minimax

### 2.3 Điều kiện thắng

**Thắng ngay lập tức (Immediate Win):**
Người chơi thắng khi tạo được **4 quân liên tiếp** theo một trong **4 hướng chính**:

#### Hướng 1: Ngang (→)
- **Mô tả:** 4 quân cùng hàng, cột liên tiếp
- **Ví dụ:** Hàng 10, cột 7-8-9-10 (hoặc bất kỳ 4 cột liên tiếp nào)
- **Mã kiểm tra:**
  ```
  Nếu từ (r, c) có 4 quân cùng giá trị ở
  (r, c), (r, c+1), (r, c+2), (r, c+3)
  → Thắng
  ```

#### Hướng 2: Dọc (↓)
- **Mô tả:** 4 quân cùng cột, hàng liên tiếp
- **Ví dụ:** Cột 10, hàng 7-8-9-10 (hoặc bất kỳ 4 hàng liên tiếp nào)
- **Mã kiểm tra:**
  ```
  Nếu từ (r, c) có 4 quân cùng giá trị ở
  (r, c), (r+1, c), (r+2, c), (r+3, c)
  → Thắng
  ```

#### Hướng 3: Chéo xuống (↘)
- **Mô tả:** 4 quân chéo từ trên trái xuống dưới phải
- **Ví dụ:** Từ (7, 7) đến (10, 10)
- **Mã kiểm tra:**
  ```
  Nếu từ (r, c) có 4 quân cùng giá trị ở
  (r, c), (r+1, c+1), (r+2, c+2), (r+3, c+3)
  → Thắng
  ```

#### Hướng 4: Chéo lên (↗)
- **Mô tả:** 4 quân chéo từ dưới trái lên trên phải
- **Ví dụ:** Từ (13, 7) đến (10, 10)
- **Mã kiểm tra:**
  ```
  Nếu từ (r, c) có 4 quân cùng giá trị ở
  (r, c), (r+1, c-1), (r+2, c-2), (r+3, c-3)
  → Thắng
  ```

**Lưu ý quan trọng về quy tắc thắng:**
- **Không áp dụng luật "chặn hai đầu":**
  - Trong một số luật caro truyền thống, nếu hai đầu của chuỗi 4 quân bị chặn, nó không được tính là thắng
  - Ví dụ: Mẫu `XOOOX` có 5 quân nhưng 4 quân ở giữa bị chặn ở cả hai đầu
  - **Trong chương trình này: vẫn được tính là thắng** vì chỉ kiểm tra có 4 quân liên tiếp hay không

- **Không áp dụng luật "cấm ba" hay "cấm bốn":**
  - Luật này thường áp dụng trong caro đen/trắng để cân bằng
  - **Trong chương trình này: không có hạn chế này**
  - Cả hai người chơi đều có thể tạo bất kỳ mẫu nào

- **5 quân hoặc nhiều hơn cũng được tính là thắng:**
  - Nếu tạo được 5 quân liên tiếp, vẫn được tính là thắng
  - Nếu tạo được 6 quân liên tiếp, vẫn được tính là thắng
  - v.v.

### 2.4 Trường hợp hòa

**Điều kiện hòa:**
Trò chơi kết thúc hòa khi:
1. **Bàn cờ đầy đủ:** Tất cả 400 ô đều có quân (100% ô được chiếm)
2. **Không có người thắng:** Cả hai người chơi đều không có 4 quân liên tiếp

**Khi hòa có thể xảy ra:**
- Hòa rất hiếm trong thực tế vì để đặt 400 quân mà không có ai tạo được 4 quân liên tiếp là khó
- Trong chương trình, hòa được kiểm tra sau mỗi nước đi: nếu bàn cờ đầy và không có người thắng → kết thúc hòa

### 2.5 Trạng thái kết thúc

**Có 3 trạng thái kết thúc có thể:**

| Trạng thái | Điều kiện | Mã code |
|-----------|-----------|---------|
| **X thắng** | X có 4 quân liên tiếp | `('win', 1)` |
| **O thắng** | O có 4 quân liên tiếp | `('win', 2)` |
| **Hòa** | Bàn cờ đầy, không ai thắng | `('draw', None)` |
| **Trò chơi tiếp tục** | Bàn cờ chưa đầy, không ai thắng | `None` |

**Mã kiểm tra từ file `src/board.py`:**
```python
def is_terminal(self):
    """Kiểm tra trạng thái kết thúc của trò chơi."""
    if self.check_winner(1):
        return ('win', 1)      # X thắng
    if self.check_winner(2):
        return ('win', 2)      # O thắng
    if self.is_full():
        return ('draw', None)  # Hòa (bàn cờ đầy, không ai thắng)
    return None  # Trò chơi vẫn tiếp tục
```

### 2.6 Ưu tiên và chiến lược

**Ưu tiên trong Minimax:**
- **Nước thắng:** Nếu AI có thể thắng ngay → chọn ngay (không cần tìm kiếm sâu)
- **Nước phòng thủ:** Nếu đối thủ sắp thắng → phải chặn ngay
- **Nước tấn công:** Nếu AI có 3 quân liên tiếp → tấn công để tạo 4 quân
- **Kiểm soát trung tâm:** Nếu không có hành động cấp bách → chiếm vị trí chiến lược ở giữa bàn cờ

**Thứ tự xét nước đi (Move Ordering):**
Chương trình xét nước đi theo ưu tiên:
1. Nước **thắng ngay lập tức** (4 quân liên tiếp)
2. Nước **chặn đối thủ** (đối thủ sắp thắng)
3. Các nước khác được **sắp xếp theo heuristic** (mạnh nhất trước)

---

## 3. CÁCH BIỂU DIỄN TRẠNG THÁI BÀN CỜ

### 3.1 Cấu trúc dữ liệu chính

Trạng thái bàn cờ được biểu diễn bằng một **ma trận 2D (2-dimensional array)** kích thước **20×20**. Đây là lựa chọn tối ưu cho Caro vì các lý do:
- Truy cập nhanh O(1) tới bất kỳ ô nào
- Dễ kiểm tra các hướng (ngang, dọc, chéo)
- Phù hợp với thuật toán Minimax
- Hỗ trợ Zobrist Hashing

**Mã khởi tạo trong `src/board.py`:**
```python
class Board:
    def __init__(self, size=20):
        """Khởi tạo bàn cờ trống."""
        if size < 9:
            raise ValueError(f"Kích thước tối thiểu 9x9")
        self.size = size  # Kích thước: 20
        # Ma trận 20x20, tất cả ô ban đầu đều trống (0)
        self.grid = [[0 for _ in range(self.size)] 
                     for _ in range(self.size)]
```

### 3.2 Quy ước mã hóa (Encoding Convention)

Mỗi ô trên bàn cờ được biểu diễn bằng một **giá trị nguyên (integer)**. Quy ước mã hóa như sau:

| Giá trị | Ký hiệu | Ý nghĩa | Vai trò trong Minimax |
|--------|---------|---------|----------------------|
| **0** | `.` | Ô trống (chưa đặt quân) | Vị trí có thể đi |
| **1** | `X` | Quân của Người chơi 1 | MIN node (đối thủ) |
| **2** | `O` | Quân của Người chơi 2 (AI) | MAX node (máy tính) |

**Lý do chọn mã hóa này:**
- **Đơn giản:** Chỉ 3 giá trị (0, 1, 2), dễ lưu trữ
- **Hiệu quả:** Tiết kiệm bộ nhớ (8-bit/ô thay vì chuỗi)
- **Nhanh chóng:** Phép so sánh O(1)
- **Hỗ trợ Zobrist:** Từng ô có 3 giá trị khác nhau

### 3.3 Hệ tọa độ (Coordinate System)

Bàn cờ sử dụng hệ tọa độ **hàng-cột (row-column)**:

```
        Col 0  1  2  3 ... 19
Row 0    .    .  .  .  .   .
Row 1    .    .  .  .  .   .
Row 2    .    .  X  .  .   .  ← (2, 2)
Row 3    .    .  .  .  .   .
...
Row 19   .    .  .  .  .   .
```

**Quy ước:**
- **Hàng (row):** Từ 0 đến 19 (từ trên xuống dưới, tăng dần)
- **Cột (col):** Từ 0 đến 19 (từ trái sang phải, tăng dần)
- **Góc trên bên trái:** (0, 0) - điểm gốc
- **Góc dưới bên phải:** (19, 19) - điểm cuối
- **Tâm bàn cờ:** (10, 10) - nước đầu tiên

**Ví dụ tọa độ:**
```
(0, 0)   (0, 10)  (0, 19)
  ↓        ↓        ↓
  +--------+--------+
  |.       |        |
  +--------X--------+  ← X ở (10, 10)
  |        |        |
  +--------+--------+
  ↓        ↓        ↓
(19, 0) (19, 10) (19, 19)
```

### 3.4 Chuyển đổi giữa các dạng biểu diễn

#### 3.4.1 Hiển thị dạng ký hiệu (Board Display)

Để in bàn cờ cho người dùng, chương trình chuyển đổi như sau:

```python
def display_symbol(grid_value):
    """Chuyển giá trị grid thành ký hiệu hiển thị."""
    if grid_value == 0:
        return '.'   # Ô trống
    elif grid_value == 1:
        return 'X'   # Quân Người chơi 1
    elif grid_value == 2:
        return 'O'   # Quân AI
    else:
        return '?'   # Lỗi (không nên xảy ra)
```

**Ví dụ bàn cờ nhỏ (5×5):**

Dạng grid (mã hóa số):
```python
grid = [
    [0, 0, 1, 0, 0],  # Hàng 0
    [0, 2, 0, 2, 0],  # Hàng 1
    [1, 0, 0, 0, 1],  # Hàng 2
    [0, 0, 0, 0, 0],  # Hàng 3
    [0, 2, 0, 0, 0],  # Hàng 4
]
```

Dạng hiển thị (ký hiệu):
```
  0 1 2 3 4
0 . . X . .
1 . O . O .
2 X . . . X
3 . . . . .
4 . O . . .
```

#### 3.4.2 Nhập nước đi từ người dùng

Khi người dùng nhập nước đi, chương trình chuyển đổi từ ký hiệu thành tọa độ:

```python
def get_player_move(board):
    """Lấy nước đi từ người chơi."""
    while True:
        move_str = input("Nhập nước đi (ví dụ: A1, B5): ").strip().upper()
        # Chuyển 'A' → 0, 'B' → 1, ..., 'T' → 19
        col = ord(move_str[0]) - ord('A')
        # Chuyển '1' → 0, '2' → 1, ..., '20' → 19
        row = int(move_str[1:]) - 1
        
        if board.is_valid_move(row, col):
            return row, col
        print("Nước đi không hợp lệ!")
```

### 3.5 Các phương thức xử lý trạng thái bàn cờ

#### 3.5.1 Thực hiện nước đi (Make Move)

```python
def make_move(self, row, col, player):
    """
    Đặt quân 'player' tại vị trí (row, col).
    
    Args:
        row (int): Chỉ số hàng [0, 19]
        col (int): Chỉ số cột [0, 19]
        player (int): 1 (X) hoặc 2 (O)
    
    Returns:
        bool: True nếu thành công, False nếu không hợp lệ
    
    Ví dụ:
        >>> board.make_move(10, 10, 1)  # X đặt tại (10, 10)
        True
        >>> board.make_move(10, 10, 2)  # Ô đã có quân
        False
    """
    if self.is_valid_move(row, col):
        self.grid[row][col] = player  # Cập nhật grid
        return True
    return False
```

**Độ phức tạp:** O(1)  
**Ưu điểm:** Nhanh, thích hợp cho Minimax

#### 3.5.2 Hoàn tác nước đi (Undo Move)

```python
def undo_move(self, row, col):
    """
    Hoàn tác nước đi bằng cách đặt ô về trống (0).
    Rất quan trọng cho Minimax/Alpha-Beta Pruning.
    
    Args:
        row (int): Chỉ số hàng
        col (int): Chỉ số cột
    
    Ví dụ:
        >>> board.make_move(10, 10, 1)
        >>> board.undo_move(10, 10)  # Ô (10, 10) lại trống
    """
    if 0 <= row < self.size and 0 <= col < self.size:
        self.grid[row][col] = 0
```

**Độ phức tạp:** O(1)  
**Tầm quan trọng:** Cực kỳ quan trọng cho thuật toán tìm kiếm

#### 3.5.3 Kiểm tra nước đi hợp lệ (Validate Move)

```python
def is_valid_move(self, row, col):
    """
    Kiểm tra nước đi có hợp lệ không.
    
    Điều kiện:
    1. (row, col) nằm trong bàn cờ: 0 ≤ row, col < 20
    2. Ô phải trống: grid[row][col] == 0
    
    Returns:
        bool: True nếu hợp lệ, False nếu không
    """
    return (0 <= row < self.size 
            and 0 <= col < self.size 
            and self.grid[row][col] == 0)
```

**Độ phức tạp:** O(1)  
**Sử dụng:** Kiểm tra trước khi gọi make_move()

#### 3.5.4 Sinh danh sách nước đi hợp lệ (Get Valid Moves)

```python
def get_valid_moves(self):
    """
    Trả về danh sách các ô hợp lệ để đi.
    
    Tối ưu hóa: Chỉ xét các ô gần quân cờ (bán kính 1).
    - Giảm số nước từ 400 xuống ~30-50
    - Tăng hiệu năng Minimax 10x
    
    Trường hợp đặc biệt:
    - Nếu bàn cờ trống → trả về [(10, 10)] (tâm)
    
    Returns:
        list[tuple]: Danh sách (row, col) hợp lệ
    """
    moves = set()
    has_piece = False
    
    for r in range(self.size):
        for c in range(self.size):
            if self.grid[r][c] != 0:
                has_piece = True
                # Duyệt 8 ô lân cận
                for dr in range(-1, 2):
                    for dc in range(-1, 2):
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        # Chỉ thêm nếu hợp lệ
                        if (0 <= nr < self.size 
                            and 0 <= nc < self.size 
                            and self.grid[nr][nc] == 0):
                            moves.add((nr, nc))
    
    if not has_piece:
        return [(self.size // 2, self.size // 2)]
    
    return list(moves)
```

**Độ phức tạp:** O(400) → O(50) sau khi tối ưu  
**Tác động:** Giảm 8× số nhánh trong cây Minimax

#### 3.5.5 Kiểm tra điều kiện thắng (Check Winner)

```python
def check_winner(self, player):
    """
    Kiểm tra 'player' có 4 quân liên tiếp không.
    
    Quét toàn bộ bàn cờ theo 4 hướng:
    1. Ngang (→)
    2. Dọc (↓)
    3. Chéo xuống (↘)
    4. Chéo lên (↗)
    
    Returns:
        bool: True nếu có 4 quân liên tiếp, False nếu không
    
    Độ phức tạp: O(400) = O(1) vì bàn cờ cố định
    """
    for r in range(self.size):
        for c in range(self.size):
            if self.grid[r][c] == player:
                # Hướng 1: Ngang
                if (c + 3 < self.size 
                    and all(self.grid[r][c + i] == player 
                           for i in range(4))):
                    return True
                
                # Hướng 2: Dọc
                if (r + 3 < self.size 
                    and all(self.grid[r + i][c] == player 
                           for i in range(4))):
                    return True
                
                # Hướng 3: Chéo xuống
                if (r + 3 < self.size and c + 3 < self.size 
                    and all(self.grid[r + i][c + i] == player 
                           for i in range(4))):
                    return True
                
                # Hướng 4: Chéo lên
                if (r + 3 < self.size and c - 3 >= 0 
                    and all(self.grid[r + i][c - i] == player 
                           for i in range(4))):
                    return True
    
    return False
```

**Độ phức tạp:** O(400) trong trường hợp xấu nhất  
**Tối ưu hóa:** Có thể kiểm tra từ vị trí vừa đi để O(1)

#### 3.5.6 Kiểm tra trạng thái kết thúc (Is Terminal)

```python
def is_terminal(self):
    """
    Kiểm tra trò chơi đã kết thúc chưa.
    
    Returns:
        ('win', 1): Người chơi 1 thắng
        ('win', 2): Người chơi 2 thắng
        ('draw', None): Hòa
        None: Trò chơi vẫn tiếp tục
    """
    if self.check_winner(1):
        return ('win', 1)
    if self.check_winner(2):
        return ('win', 2)
    if self.is_full():
        return ('draw', None)
    return None
```

**Độ phức tạp:** O(400)  
**Gọi:** Sau mỗi nước đi để kiểm tra kết thúc

### 3.6 Lợi ích của cách biểu diễn này

| Lợi ích | Giải thích |
|---------|-----------|
| **Đơn giản** | Chỉ 3 giá trị, dễ hiểu, dễ gỡ rối |
| **Hiệu quả bộ nhớ** | Ma trận 20×20 = 400 bytes (rất nhỏ) |
| **Truy cập nhanh** | O(1) cho bất kỳ ô nào |
| **So sánh nhanh** | So sánh 2 bàn cờ O(400) = O(1) |
| **Hỗ trợ Zobrist** | Dễ tính hash incrementally |
| **Hỗ trợ Minimax** | Dễ make/undo move |
| **Hiển thị dễ** | Chuyển đổi ký hiệu dễ dàng |

### 3.7 So sánh với các cách biểu diễn khác

| Biểu diễn | Ưu điểm | Nhược điểm |
|---------|---------|----------|
| **Ma trận số (0,1,2)** | Nhanh, đơn giản, nhỏ | Kém trực quan |
| **Ký hiệu ('.X O')** | Trực quan | Chậm, tốn bộ nhớ |
| **Bitboard** | Rất nhanh | Phức tạp, khó hiểu |
| **Linked List** | Linh hoạt | Chậm, tốn bộ nhớ |

**Kết luận:** Dự án chọn **ma trận số (0,1,2)** vì đó là cân bằng tốt nhất giữa tốc độ, đơn giản, và hiệu quả.

---

## 4. CÁCH SINH NƯỚC ĐI HỢP LỆ

### 4.1 Nguyên tắc sinh nước đi hợp lệ

Trong game Caro, một nước đi hợp lệ phải đáp ứng hai điều:
- Ô nằm trong phạm vi bàn cờ: `0 ≤ row < 20` và `0 ≤ col < 20`
- Ô đó phải đang trống: `grid[row][col] == 0`

Để tránh xét quá nhiều ô trống, chương trình chỉ sinh các nước đi nằm ở **gần quân cờ đã được đặt**. Đây là cách tối ưu hoá phổ biến cho các trò chơi Gomoku/Carlo.

### 4.2 Chiến lược tối ưu hoá

Trong `src/board.py`, phương thức `get_valid_moves()` không xét toàn bộ 400 ô. Thay vào đó, nếu bàn cờ đã có quân, chỉ xét các ô trống nằm trong **bán kính 1 ô** quanh mỗi quân đã có.

Lợi ích:
- Giảm số nhánh cần xét từ 400 xuống khoảng 30-50
- Tăng tốc Minimax và Alpha-Beta đáng kể
- Vẫn giữ được các nước đi quan trọng gần vùng chiến lược

### 4.3 Cách hoạt động của `get_valid_moves()`

```python
def get_valid_moves(self):
    """
    Trả về danh sách các ô hợp lệ để đi.

    Tối ưu hóa: Chỉ xét các ô gần quân cờ (bán kính 1).
    - Giảm số nước từ 400 xuống ~30-50
    - Tăng hiệu năng Minimax 10x

    Trường hợp đặc biệt:
    - Nếu bàn cờ trống → trả về [(10, 10)] (tâm)

    Returns:
        list[tuple]: Danh sách (row, col) hợp lệ
    """
    moves = set()
    has_piece = False

    for r in range(self.size):
        for c in range(self.size):
            if self.grid[r][c] != 0:
                has_piece = True
                # Duyệt 8 ô lân cận
                for dr in range(-1, 2):
                    for dc in range(-1, 2):
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if (0 <= nr < self.size 
                            and 0 <= nc < self.size 
                            and self.grid[nr][nc] == 0):
                            moves.add((nr, nc))

    if not has_piece:
        return [(self.size // 2, self.size // 2)]

    return list(moves)
```

### 4.4 Các trường hợp đặc biệt

1. **Bàn cờ hoàn toàn trống:**
   - Trả về duy nhất ô trung tâm `(10, 10)`.
   - Vì đây là vị trí tốt nhất để mở đầu trong Caro.

2. **Bàn cờ có quân:**
   - Sinh nước đi từ các ô trống quanh quân hiện tại.
   - Không sinh nước đi ở các vùng quá xa vì khả năng hữu ích thấp.

### 4.5 Tác động đến thuật toán tìm kiếm

- Với cách sinh nước đi này, **Minimax** và **Alpha-Beta** chỉ còn xét các vị trí khả thi nhất.
- Điều này giúp giảm mạnh số node trong cây tìm kiếm.
- Trong thực tế, số nước đi trung bình giảm từ 400 xuống khoảng **30-50**.

---

## 5. CÁCH KIỂM TRA TRẠNG THÁI KẾT THÚC

### 5.1 Mục đích kiểm tra

Sau mỗi nước đi, chương trình cần kiểm tra xem trò chơi đã kết thúc hay chưa. Mục đích là:
- Phát hiện người chơi đã thắng
- Phát hiện hòa khi bàn cờ đầy
- Dừng thuật toán Minimax/Alpha-Beta khi đã gặp trạng thái terminal

### 5.2 Phương thức `is_terminal()`

Trong `src/board.py`, phương thức `is_terminal()` thực hiện kiểm tra toàn diện:
- Kiểm tra X thắng
- Kiểm tra O thắng
- Kiểm tra bàn cờ đầy

**Mã tương ứng:**

```python
def is_terminal(self):
    """
    Kiểm tra trò chơi đã kết thúc chưa.

    Returns:
        ('win', 1): Người chơi 1 thắng
        ('win', 2): Người chơi 2 thắng
        ('draw', None): Hòa
        None: Trò chơi vẫn tiếp tục
    """
    if self.check_winner(1):
        return ('win', 1)
    if self.check_winner(2):
        return ('win', 2)
    if self.is_full():
        return ('draw', None)
    return None
```

### 5.3 Các thành phần kiểm tra

#### 5.3.1 Kiểm tra người thắng

Hàm `check_winner(player)` quét toàn bộ bàn cờ theo 4 hướng:
- Ngang
- Dọc
- Chéo xuống (\)
- Chéo lên (/)

Nếu tìm thấy một dãy 4 quân liên tiếp của cùng một người chơi, hàm trả về `True`.

#### 5.3.2 Kiểm tra hòa

Hàm `is_full()` kiểm tra xem bàn cờ đã đầy hay chưa:
- Nếu không còn ô trống (`0`), bàn cờ được coi là đầy
- Nếu chưa có người thắng, `is_terminal()` trả về `('draw', None)`

#### 5.3.3 Kết hợp trạng thái

Phương thức `is_terminal()` kiểm tra theo thứ tự:
1. X thắng
2. O thắng
3. Hòa
4. Nếu chưa có điều kiện nào trên → trò chơi tiếp tục

### 5.4 Ảnh hưởng lên trò chơi và AI

- **Game loop:** Dùng kết quả `is_terminal()` để dừng trò chơi và thông báo kết quả cho người chơi.
- **AI search:** Khi đánh giá cây Minimax/Alpha-Beta, nếu gặp trạng thái terminal thì không mở rộng thêm.
- **Hiệu năng:** Tránh tìm kiếm tiếp trong các trạng thái đã kết thúc.

### 5.5 Ví dụ trạng thái terminal

| Kịch bản | Mô tả | Kết quả |
|---------|-------|---------|
| X có 4 quân ngang | `XXXX` liên tiếp | `('win', 1)` |
| O có 4 quân chéo | `OOOO` theo đường chéo | `('win', 2)` |
| Bàn đầy, không ai thắng | 400 ô đầy | `('draw', None)` |

---

## 6. THUẬT TOÁN MINIMAX ĐÃ CÀI ĐẶT

### 6.1 Mục tiêu của Minimax

Thuật toán Minimax được cài đặt trong `src/ai.py` nhằm tìm nước đi tốt nhất cho AI bằng cách giả lập các nước đi tương lai và so sánh kết quả.
- MAX: AI (quân O) cố gắng tối đa hóa điểm số.
- MIN: Người chơi (quân X) cố gắng tối thiểu hóa điểm số.

### 6.2 Các thành phần chính của Minimax

1. `minimax(board, depth, is_maximizing)`
   - Hàm bắt đầu tìm kiếm.
   - Thiết lập thời gian và đếm số node đã duyệt.
   - Trả về `best_move`, `best_score`, `nodes_visited`, `execution_time`.

2. `_minimax_recursive(board, depth, is_maximizing)`
   - Hàm đệ quy thực sự của Minimax.
   - Nếu trạng thái là terminal, trả về điểm từ `_terminal_score()`.
   - Nếu đạt độ sâu 0, trả về điểm heuristic từ `self.evaluator.evaluate()`.
   - Sinh ứng viên nước đi theo mức độ thông minh (easy/medium/hard).
   - MAX chọn điểm lớn nhất, MIN chọn điểm nhỏ nhất.

3. `_terminal_score(terminal, depth)`
   - Nếu AI thắng: `WIN_SCORE + depth`.
   - Nếu AI thua: `-WIN_SCORE - depth`.
   - Nếu hòa: `DRAW_SCORE`.
   - Dùng `depth` để ưu tiên thắng sớm hơn và giảm thua muộn hơn.

### 6.3 Quy trình Minimax đã cài đặt

```python
best_score, best_move = self._minimax_recursive(
    board, depth, is_maximizing
)
```

Trong `_minimax_recursive`:
- Kiểm tra trạng thái kết thúc bằng `board.is_terminal()`.
- Nếu depth == 0, trả về heuristic `self.evaluator.evaluate(board, self.ai_player)`.
- Sinh nước đi ứng viên với `_get_ordered_candidates(board, is_maximizing)`.
- Với mỗi ứng viên:
  - Thực hiện nước đi `board.make_move(r, c, player)`.
  - Gọi đệ quy với `depth - 1` và chuyển hóa MAX/MIN.
  - Hoàn tác nước đi `board.undo_move(r, c)`.
  - Cập nhật `best_move` khi tìm được điểm tốt hơn.

### 6.4 Sinh ứng viên và ưu tiên nước đi

Thuật toán Minimax không xét tất cả nước đi có thể có. Nó dùng `_get_ordered_candidates()` để giới hạn số ứng viên:
- Mức độ Easy: chọn ngẫu nhiên các nước đi hợp lệ.
- Mức độ Medium: ưu tiên nước thắng ngay và nước chặn.
- Mức độ Hard: thêm heuristic nâng cao và phát hiện chặn toàn diện.

Điều này giúp Minimax giảm số node phải xét mà vẫn giữ được chất lượng quyết định.

### 6.5 Tính năng báo cáo của Minimax

Hàm `get_best_move_minimax(board)` in ra bảng kết quả:
- Thuật toán: Minimax (không cắt nhánh)
- Độ sâu
- Nước đi
- Score
- Nodes visited
- Thời gian thực thi

### 6.6 Đặc điểm cài đặt

- Minimax chạy ở mức độ **depth 2** cho chế độ Easy.
- Không dùng cắt nhánh Alpha-Beta.
- Dùng hàm heuristic trong `src/evaluator.py` để đánh giá nút lá.
- Dựa vào `board.get_valid_moves()` và `_get_ordered_candidates()` để hạn chế nhánh.

---

## 7. THUẬT TOÁN ALPHA-BETA ĐÃ CÀI ĐẶT

### 7.1 Mục tiêu của Alpha-Beta

Alpha-Beta Pruning là biến thể của Minimax, giữ nguyên kết quả nhưng cắt bớt các nhánh không cần thiết.
- MAX (AI) vẫn cố gắng tối đa hóa điểm.
- MIN (Người chơi) vẫn cố gắng tối thiểu hóa điểm.
- Alpha và Beta được dùng để loại bỏ các phép toán không ảnh hưởng tới quyết định cuối cùng.

### 7.2 Các thành phần chính của Alpha-Beta

1. `alpha_beta(board, depth, alpha, beta, is_maximizing)`
   - Hàm bắt đầu tìm kiếm với `alpha = -inf`, `beta = +inf`.
   - Nếu dùng Transposition Table, tính hash ban đầu.
   - Trả về `best_move`, `best_score`, `nodes_visited`, `execution_time`.

2. `_alpha_beta_recursive(board, depth, alpha, beta, is_maximizing)`
   - Hàm đệ quy chính của Alpha-Beta.
   - Tra cứu Transposition Table nếu có.
   - Kiểm tra terminal state và depth == 0 tương tự Minimax.
   - Sinh ứng viên bằng `_get_ordered_candidates()`.
   - Nếu MAX: cập nhật `alpha` và cắt nhánh khi `alpha >= beta`.
   - Nếu MIN: cập nhật `beta` và cắt nhánh khi `beta <= alpha`.

3. Transposition Table (nếu dùng)
   - Lưu lại kết quả tìm kiếm theo hash bàn cờ.
   - Tránh tính lại cùng một trạng thái với cùng hoặc độ sâu nhỏ hơn.
   - Lưu flag `'upper'`, `'lower'`, `'exact'` để tái sử dụng chính xác.

### 7.3 Quy trình Alpha-Beta đã cài đặt

```python
best_move, best_score = self._alpha_beta_recursive(
    board, depth, float('-inf'), float('inf'), True
)
```

Trong `_alpha_beta_recursive`:
- Nếu có Transposition Table, tra cứu trước khi mở rộng.
- Nếu terminal hoặc depth == 0, trả về điểm và không mở rộng thêm.
- Sinh các nước đi ứng viên ưu tiên bằng `_get_ordered_candidates()`.
- Với mỗi ứng viên:
  - Thực hiện nước đi.
  - Cập nhật hash nếu dùng Zobrist.
  - Gọi đệ quy với `depth - 1`.
  - Hoàn tác nước đi và hash.
  - Cập nhật `alpha` hoặc `beta`.
  - Nếu `alpha >= beta` (MAX) hoặc `beta <= alpha` (MIN) thì cắt nhánh.

### 7.4 Zobrist Hashing và Transposition Table

- Zobrist Hashing tạo hash nhanh cho bàn cờ bằng XOR incremental.
- Khi thực hiện hoặc hoàn tác nước đi, hash được cập nhật O(1).
- Transposition Table dùng hash để cache kết quả tìm kiếm.
- Ở chế độ Hard, tính năng này giúp Alpha-Beta nhanh hơn và tránh làm lại công việc.

### 7.5 Tính năng báo cáo của Alpha-Beta

Hàm `get_best_move_alpha_beta(board)` in ra bảng kết quả:
- Thuật toán: Alpha-Beta Pruning
- Độ sâu
- Nước đi
- Score
- Nodes visited
- Thời gian thực thi

### 7.6 Đặc điểm cài đặt

- Alpha-Beta sử dụng cắt nhánh để giảm số node cần xét.
- Dùng cùng hàm heuristic với Minimax ở lá.
- Có thể bật Transposition Table và Zobrist Hashing để tăng tốc.
- Với cùng độ sâu, Alpha-Beta thường hiệu quả hơn Minimax nhiều lần.

---

## 8. HÀM ĐÁNH GIÁ TRẠNG THÁI

### 8.1 Mục đích của hàm đánh giá

Hàm đánh giá (heuristic) đo chất lượng trạng thái bàn cờ khi đã đạt giới hạn độ sâu tìm kiếm hoặc khi cần so sánh nước đi. Đây là thành phần quyết định chất lượng AI khi không thể tính toán hết cây trò chơi.

### 8.2 Các cấp độ đánh giá

Hàm `CaroEvaluator` trong `src/evaluator.py` có ba cấp độ:
- **Level 0 (Easy):** Window scoring cơ bản
- **Level 1 (Medium):** Window + Chain scanning
- **Level 2 (Hard):** Advanced + Threat detection + Center control

### 8.3 Cấu trúc chung

Hàm chính là `evaluate(board_state, player)`:
- Nếu `level == 0`: gọi `_evaluate_basic()`
- Nếu `level == 1`: gọi `_evaluate_medium()`
- Nếu `level == 2`: gọi `_evaluate_advanced()`

Điểm trả về là số thực, dương nếu có lợi cho `player`, âm nếu bất lợi.

### 8.4 Level 0 - Basic

Hàm `_evaluate_basic()` đánh giá bằng cách:
- Quét các cửa sổ 4 ô liên tiếp theo 4 hướng
- Nếu cửa sổ chỉ có quân `player`, cộng điểm theo `WINDOW_SCORES_BASIC`
- Nếu cửa sổ có quân đối thủ, bỏ qua
- Điểm cuối cùng là `my_score - opp_score`

Bảng điểm basic:
- 4 quân: 100.000
- 3 quân: 500
- 2 quân: 50
- 1 quân: 5

### 8.5 Level 1 - Medium

Hàm `_evaluate_medium()` kết hợp:
- `my_window` và `opp_window` dựa vào `WINDOW_SCORES_ADVANCED`
- `my_chain` và `opp_chain` từ `_chain_score()`
- Tính tổng `my_total * 1.05 - opp_total * 1.1`

Điều này nghĩa là AI ưu tiên phòng thủ hơn tấn công vì hệ số đối thủ nặng hơn.

### 8.6 Level 2 - Advanced

Hàm `_evaluate_advanced()` gồm nhiều thành phần:
- Window score
- Chain score
- Threat analysis (`open_3`, `half_3`, `open_2`)
- Center control bonus
- Double-threat bonus
- Penalty khi đối thủ có threat nguy hiểm

Điểm cuối:
- `my_total * 1.05 - opp_total * 1.15 + center_bonus`

### 8.7 Chi tiết phương pháp đánh giá

#### Window scanning

Hàm `_window_score()` quét mọi cửa sổ 4 ô theo 4 hướng. Nếu cửa sổ chỉ chứa quân của player thì cộng điểm.
- 4 ô liên tiếp: thắng
- Có quân đối thủ: bỏ qua

#### Chain scanning

Hàm `_chain_score()` đếm chuỗi liên tiếp và số đầu mở:
- `.OOO.` → 3 quân, 2 đầu mở
- `XOOO.` → 3 quân, 1 đầu mở
- `XOOOX` → 3 quân, 0 đầu mở

Bảng điểm chain dùng `CHAIN_SCORES` để cho điểm tương ứng.

#### Threat analysis

Hàm `_analyze_threats()` đếm:
- `open_3`: 3 quân với 2 đầu mở
- `half_3`: 3 quân với 1 đầu mở
- `open_2`: 2 quân với 2 đầu mở

Nếu đối thủ có threat nguy hiểm, AI sẽ bị phạt nặng.

#### Center control

Hàm `_center_control_score()` thưởng điểm cho quân nằm gần trung tâm bàn cờ và phạt đối thủ xa trung tâm.

### 8.8 Đánh giá nhanh cho move ordering

Hàm `quick_move_score(board_state, row, col, player)` dùng để sắp xếp nước đi ứng viên:
- Quét lân cận 4 hướng quanh nước đi
- Đánh giá tiềm năng tấn công và phòng thủ
- Thêm điểm trung tâm

Hàm này giúp Alpha-Beta cắt nhánh hiệu quả hơn bằng cách xét nước đi tốt trước.

---

## 9. THIẾT KẾ CÁC TRẠNG THÁI THỬ NGHIỆM

### 9.1 Mục tiêu thử nghiệm

Mục tiêu của phần thử nghiệm là đánh giá chất lượng và hiệu năng của hai thuật toán:
- Minimax (không cắt nhánh)
- Alpha-Beta Pruning (cắt nhánh)

Các chỉ số chính được so sánh:
- Số node đã duyệt
- Thời gian thực thi
- Nước đi tốt nhất tìm được
- Điểm đánh giá (score)

### 9.2 Thiết kế trạng thái kiểm thử

Benchmark sử dụng 5 trạng thái bàn cờ được tạo cứng trong `benchmark/run_benchmark.py`:

1. **Đầu ván (4 nước)**
   - Bàn cờ mới, chỉ có vài nước đầu.
   - Mục tiêu: kiểm tra hiệu năng khi trò chơi còn mở.

2. **Giữa ván (14 nước)**
   - Nhiều quân đã được đặt và có cấu trúc tấn công/phòng thủ.
   - Mục tiêu: đánh giá hiệu năng trong trạng thái phức tạp hơn.

3. **Máy có thể thắng ngay**
   - O đã có 3 quân liên tiếp và có nước thắng gần kề.
   - Mục tiêu: kiểm tra khả năng phát hiện nước thắng ngay.

4. **Người sắp thắng, máy cần chặn**
   - X đã có 3 quân liên tiếp và AI phải chặn.
   - Mục tiêu: kiểm tra khả năng phòng thủ và chọn nước chặn đúng.

5. **Hai bên tấn công (16 nước)**
   - Cả hai bên đều đã triển khai nhiều quân.
   - Mục tiêu: kiểm tra hiệu suất trong trạng thái chiến đấu cân bằng.

### 9.3 Quy trình benchmark

Mỗi trạng thái được dùng để chạy cả hai thuật toán với các độ sâu:
- depth = 1
- depth = 2
- depth = 3

Với mỗi tổ hợp, chương trình tạo đối tượng `CaroAI`:
```python
ai = CaroAI(depth=depth, ai_player=2, smart_level=2, mode=algo)
```
Rồi gọi `ai.get_best_move(board)` để thu thập:
- `best_move`
- `score`
- `nodes_visited`
- `execution_time`

Kết quả được in ra màn hình và đồng thời lưu vào file CSV `benchmark/results.csv`.

### 9.4 Các chỉ số đánh giá

Benchmark tính toán các chỉ số quan trọng:
- **Nodes reduction:** phần trăm giảm node khi dùng Alpha-Beta so với Minimax
- **Speedup:** tỷ lệ nhanh hơn về thời gian thực thi
- **Move agreement:** xem hai thuật toán có chọn cùng nước đi hay không

### 9.5 Kiểm thử unit

Ngoài benchmark, dự án còn có kiểm thử đơn vị trong `tests/test_board.py`:
- `test_initial_board`: kiểm tra khởi tạo bàn và nước đi hợp lệ
- `test_make_move`: kiểm tra thực hiện nước đi và kiểm tra nước đi hợp lệ
- `test_check_winner_horizontal`: kiểm tra phát hiện thắng ngang

Các test này bảo đảm logic bàn cờ cơ bản hoạt động đúng trước khi đánh giá AI.

---

## 10. BẢNG KẾT QUẢ THỰC NGHIỆM

Dưới đây là bảng thống kê kết quả chạy benchmark so sánh hai thuật toán Minimax và Alpha-Beta. Cùng một độ sâu và trạng thái, Alpha-Beta giúp cắt giảm rất nhiều node trong khi vẫn đưa ra nước đi tương đương.

| Trạng thái | Thuật toán | Độ sâu | Nước đi chọn | Điểm số (Score) | Node đã duyệt | Thời gian (s) |
| --- | --- | --- | --- | --- | --- | --- |
| Đầu ván (4 nước) | minimax | 1 | (9, 12) | 122099.75 | 15 | 0.0187 |
| Đầu ván (4 nước) | alphabeta | 1 | (9, 12) | 122099.75 | 15 | 0.0176 |
| Đầu ván (4 nước) | minimax | 2 | (9, 12) | 16428.25 | 197 | 0.2310 |
| Đầu ván (4 nước) | alphabeta | 2 | (9, 12) | 16428.25 | 31 | 0.0315 |
| Đầu ván (4 nước) | minimax | 3 | (9, 12) | 1000000.00 | 2687 | 3.3048 |
| Đầu ván (4 nước) | alphabeta | 3 | (9, 12) | 1000000.00 | 211 | 0.2424 |
| Giữa ván (14 nước) | minimax | 1 | (11, 8) | 1000000.00 | 2 | 0.0003 |
| Giữa ván (14 nước) | alphabeta | 1 | (11, 8) | 1000000.00 | 2 | 0.0003 |
| Giữa ván (14 nước) | minimax | 2 | (11, 8) | 1000001.00 | 2 | 0.0003 |
| Giữa ván (14 nước) | alphabeta | 2 | (11, 8) | 1000001.00 | 2 | 0.0003 |
| Giữa ván (14 nước) | minimax | 3 | (11, 8) | 1000002.00 | 2 | 0.0003 |
| Giữa ván (14 nước) | alphabeta | 3 | (11, 8) | 1000002.00 | 2 | 0.0003 |
| Máy có thể thắng (3 quân)| minimax | 1 | (10, 8) | 1000000.00 | 2 | 0.0001 |
| Máy có thể thắng (3 quân)| alphabeta | 1 | (10, 8) | 1000000.00 | 2 | 0.0003 |
| Máy có thể thắng (3 quân)| minimax | 2 | (10, 8) | 1000001.00 | 2 | 0.0001 |
| Máy có thể thắng (3 quân)| alphabeta | 2 | (10, 8) | 1000001.00 | 2 | 0.0001 |
| Máy có thể thắng (3 quân)| minimax | 3 | (10, 8) | 1000002.00 | 2 | 0.0001 |
| Máy có thể thắng (3 quân)| alphabeta | 3 | (10, 8) | 1000002.00 | 2 | 0.0001 |
| Người sắp thắng (cần chặn)| minimax | 1 | (12, 10)| -27998.50 | 3 | 0.0032 |
| Người sắp thắng (cần chặn)| alphabeta | 1 | (12, 10)| -27998.50 | 3 | 0.0036 |
| Người sắp thắng (cần chặn)| minimax | 2 | (12, 10)| -1000000.00 | 5 | 0.0011 |
| Người sắp thắng (cần chặn)| alphabeta | 2 | (12, 10)| -1000000.00 | 5 | 0.0010 |
| Người sắp thắng (cần chặn)| minimax | 3 | (12, 10)| -1000001.00 | 5 | 0.0010 |
| Người sắp thắng (cần chặn)| alphabeta | 3 | (12, 10)| -1000001.00 | 5 | 0.0010 |
| Hai bên tấn công (16 nước)| minimax | 1 | TBD | 1000001.00 | 1 | 0.0000 |
| Hai bên tấn công (16 nước)| alphabeta | 1 | TBD | 1000001.00 | 1 | 0.0000 |
| Hai bên tấn công (16 nước)| minimax | 2 | TBD | 1000002.00 | 1 | 0.0000 |
| Hai bên tấn công (16 nước)| alphabeta | 2 | TBD | 1000002.00 | 1 | 0.0000 |
| Hai bên tấn công (16 nước)| minimax | 3 | TBD | 1000003.00 | 1 | 0.0000 |
| Hai bên tấn công (16 nước)| alphabeta | 3 | TBD | 1000003.00 | 1 | 0.0000 |

*(Lưu ý: Thời gian đo lường có thể thay đổi nhẹ tùy theo cấu hình phần cứng chạy benchmark).*

---

## 11. NHẬN XÉT VỀ SỐ TRẠNG THÁI ĐÃ XÉT VÀ THỜI GIAN CHẠY

Dựa vào bảng kết quả thực nghiệm ở Phần 10, ta có thể rút ra một số nhận xét quan trọng về hiệu năng của hai thuật toán:

### 11.1 Về số lượng trạng thái (Node) đã xét và Cách cài đặt (Move Ordering)
- **Thực tế benchmark:** Ở các trạng thái "Đầu ván" (khi không gian tìm kiếm rộng), sự khác biệt là vô cùng rõ rệt. Khi tăng độ sâu lên 3, thuật toán Minimax cơ bản phải duyệt qua **2.687** trạng thái. Trong khi đó, Alpha-Beta chỉ cần duyệt **211** trạng thái (giảm hơn **92%** số lượng node cần xét). Ở các ván đấu đã rõ ràng (cần chặn hoặc sắp thắng), cả hai thuật toán đều duyệt số node rất nhỏ (2-5 node).
- **Phân tích cách cài đặt:** Việc Alpha-Beta cắt tỉa được tới 92% số node phụ thuộc rất lớn vào **chiến lược sắp xếp nước đi (Move Ordering)**. Trong file `src/ai.py`, phương thức `_get_ordered_candidates()` đã được cài đặt để ưu tiên đưa các nước đi có tiềm năng (như thắng ngay, hoặc chặn đối thủ) lên đầu danh sách duyệt. Vì các nhánh tốt nhất được xét đầu tiên, các ranh giới `alpha` và `beta` nhanh chóng được thu hẹp, khiến các nhánh kém hơn ở phía sau bị cắt bỏ (pruning) hàng loạt mà không cần duyệt sâu thêm.
- Hơn nữa, phương thức `get_valid_moves()` trong `src/board.py` chỉ sinh các nước đi nằm trong bán kính 1 ô xung quanh các quân cờ đã đánh. Cài đặt này giúp branching factor ban đầu giảm từ 400 ô xuống chỉ còn khoảng 30-50 ô, giúp hạn chế sự bùng nổ tổ hợp ngay từ đầu.

### 11.2 Về thời gian chạy (Execution Time) và Tối ưu hóa hàm đánh giá
- **Thực tế benchmark:** Thuật toán Alpha-Beta cho thời gian thực thi nhanh hơn hẳn so với Minimax. Cụ thể ở Depth = 3, Minimax mất **3.3 giây** để ra quyết định, trong khi Alpha-Beta chỉ mất **0.24 giây** (nhanh hơn xấp xỉ **13.6 lần**).
- **Phân tích cách cài đặt:** Thời gian chạy tỷ lệ thuận với số node cần duyệt. Quá trình kiểm tra trạng thái kết thúc (`board.is_terminal()`) và đánh giá heuristic (`CaroEvaluator.evaluate()` trong `src/evaluator.py`) tại các node lá là những tác vụ tốn kém CPU nhất. Nhờ cắt giảm 92% số node, Alpha-Beta đã tiết kiệm được hàng ngàn lời gọi hàm heuristic phức tạp (Window scanning, Threat analysis), từ đó mang lại thời gian phản hồi lý tưởng (0.24s) để đảm bảo trải nghiệm chơi game mượt mà.

**Kết luận chung:** Alpha-Beta Pruning không chỉ là lý thuyết mà sự kết hợp khéo léo với **Move Ordering** và **Heuristic** trong mã nguồn thực tế đã giúp thuật toán giữ nguyên độ chính xác (cùng tìm ra một `best_move`) nhưng tối ưu hóa vượt bậc về thời gian và không gian. Đây là minh chứng rõ ràng cho hiệu quả cài đặt của đồ án.

---

## 12. NHẬN XÉT VỀ ẢNH HƯỞNG CỦA ĐỘ SÂU TÌM KIẾM (DEPTH)

Dựa trên dữ liệu từ quá trình thực nghiệm, biến số `depth` (độ sâu của cây tìm kiếm) có tác động kép đến cả chất lượng AI và hiệu năng hệ thống:

### 12.1 Ảnh hưởng đến chất lượng quyết định (Độ thông minh)
- **Thực tế benchmark:** Khi xét trạng thái "Đầu ván", điểm số (Score) đánh giá nước đi thay đổi đáng kể khi tăng độ sâu: từ $122.099$ (Depth=1) xuống $16.428$ (Depth=2) và vọt lên mức tối đa $1.000.000$ (Depth=3).
- **Đánh giá qua cách cài đặt:** Trong mã nguồn, tham số `depth` kiểm soát điểm dừng của hàm đệ quy `_minimax_recursive` và `_alpha_beta_recursive`. Khi `depth` thấp (1 hoặc 2), AI bị "thiển cận" (Horizon Effect) - nó chỉ ra quyết định dựa trên các lợi ích trước mắt do hàm `CaroEvaluator.evaluate()` trả về. Tuy nhiên, khi `depth` đạt đến 3, AI được cài đặt để mô phỏng và nhìn thấu các chuỗi nước đi tương lai xa hơn, qua đó phát hiện được "sát chiêu" (nước cờ dẫn đến chiến thắng tất yếu) mà ở các độ sâu thấp không thể nhìn thấy, thể hiện qua điểm số $1.000.000$ (WIN_SCORE).

### 12.2 Ảnh hưởng đến độ phức tạp thuật toán và thời gian chạy
- **Thực tế benchmark:** Khi độ sâu tăng tuyến tính (1 $\rightarrow$ 2 $\rightarrow$ 3), số lượng node sinh ra tăng theo cấp số nhân. Riêng đối với Minimax, số lượng node duyệt tăng vọt từ $15 \rightarrow 197 \rightarrow 2.687$ (tốn 3.3s).
- **Đánh giá qua cách cài đặt:** Hiện tượng này phản ánh đúng bản chất lý thuyết của thuật toán với độ phức tạp $O(b^d)$. Dù mã nguồn của hàm `get_valid_moves()` đã tối ưu hóa biến $b$ (branching factor) bằng cách chỉ xét các ô liền kề quân cờ có sẵn (giảm $b$ từ 400 xuống 30-50), nhưng khi $d$ (depth) tăng, số node của Minimax vẫn bùng nổ tổ hợp. Nhờ cài đặt kỹ thuật cắt tỉa $\alpha-\beta$ hiệu quả (kết hợp Move Ordering), độ phức tạp được đưa về gần $O(b^{d/2})$, cụ thể số node chỉ tăng từ $15 \rightarrow 31 \rightarrow 211$. 

**Kết luận:** Để AI chơi cờ Caro đủ mạnh, ta cần thiết lập độ sâu `depth` lớn. Tuy nhiên, nếu chỉ dùng Minimax thuần túy thì phần cứng sẽ không thể đáp ứng được thời gian thực thi (Time Limit Exceeded). Alpha-Beta Pruning chính là chiếc chìa khóa cài đặt bắt buộc giúp giải quyết bài toán cân bằng giữa độ sâu (sự thông minh) và tốc độ (thời gian phản hồi).

---

## 13. ƯU ĐIỂM VÀ HẠN CHẾ CỦA CHƯƠNG TRÌNH

### 13.1 Ưu điểm nổi bật
- **Tối ưu hóa hiệu năng chuyên sâu:** Chương trình đã cài đặt thành công nhiều kỹ thuật tối ưu cốt lõi của Game Tree Search. Ngoài việc cài đặt chuẩn xác Alpha-Beta Pruning, việc kết hợp **Move Ordering** (sắp xếp nước đi ưu tiên), thiết kế **Zobrist Hashing** kết hợp **Transposition Table** giúp AI có khả năng ghi nhớ và tránh duyệt lại các trạng thái trùng lặp, đẩy nhanh tốc độ ra quyết định một cách ngoạn mục.
- **Thiết kế Heuristic chặt chẽ:** Hàm đánh giá `CaroEvaluator` phân tích trạng thái linh hoạt theo 3 cấp độ. Heuristic được quét theo cơ chế "Window" và "Chain", có khả năng nhận diện các "Threats" (mối đe dọa mở 2 đầu, mở 3 đầu) và thưởng điểm cho việc kiểm soát trung tâm bàn cờ, giúp AI có lối chơi thông minh và tính toán chiến thuật cao.
- **Cấu trúc mã nguồn Modular:** Mã nguồn được chia tách rõ ràng thành các object (`Board`, `CaroAI`, `CaroEvaluator`), giúp việc cài đặt Unit Test (`tests/test_board.py`) và thực thi Benchmark rất thuận lợi và đảm bảo khả năng mở rộng (Scalability) của phần mềm.

### 13.2 Hạn chế và Hướng phát triển
- **Giới hạn của độ sâu tìm kiếm:** Dù Alpha-Beta hoạt động rất tốt, nhưng khi muốn cấu hình AI ở độ sâu quá lớn (VD: `depth $\ge 5$`), AI vẫn sẽ mất nhiều giây hoặc vài phút để phản hồi do không gian trạng thái của cờ Caro $20\times 20$ là khổng lồ. 
- **Hiệu ứng đường chân trời (Horizon Effect):** Vì hàm Heuristic tĩnh chỉ đánh giá tại các node lá, AI có thể đưa ra quyết định sai lầm nếu bị đối thủ gài bẫy một chuỗi sát chiêu kéo dài (những chuỗi dài hơn độ sâu tìm kiếm tối đa của nó).
- **Hướng phát triển tương lai:** Để khắc phục, đồ án có thể cải tiến thêm kỹ thuật **Iterative Deepening** (tìm kiếm sâu dần) nhằm tối ưu thời gian kiểm soát, hoặc mạnh mẽ hơn là thay thế/kết hợp thuật toán đánh giá tay hiện tại bằng kỹ thuật **Monte Carlo Tree Search (MCTS)** hay mạng nơ-ron nhân tạo (Deep Learning) để AI đạt đẳng cấp cao hơn.

---

## 14. TÀI LIỆU THAM KHẢO VÀ NGUỒN MÃ MẪU

Trong quá trình thực hiện đồ án, dự án đã tìm hiểu và tham khảo một số tài liệu học thuật cũng như mã nguồn mẫu để hoàn thiện thuật toán:

### 14.1 Tài liệu lý thuyết
1. **Bài giảng môn Cơ Sở Trí Tuệ Nhân Tạo (CSAI):** Lý thuyết trọng tâm về Game Tree Search, thuật toán Minimax và Alpha-Beta Pruning.
2. **Wikipedia (Alpha-beta pruning & Minimax):** Tìm hiểu mã giả (pseudocode) chuẩn và nguyên lý áp dụng kỹ thuật Move Ordering để tăng tỉ lệ cắt tỉa.
3. **Zobrist Hashing (GeeksforGeeks / Wikipedia):** Cơ chế băm trạng thái bàn cờ để phục vụ cài đặt Transposition Table nhằm lưu trữ và tra cứu nhanh các node đã tính toán.

### 14.2 Nguồn mã nguồn tham khảo (Repositories)
Đồ án được tự lập trình độc lập, tuy nhiên cấu trúc chương trình và một số ý tưởng thuật toán có tham khảo từ các hệ sinh thái mã nguồn mở:
- **Cấu trúc Heuristic (Window/Chain Scanning):** Ý tưởng đánh giá điểm số dựa trên các tập mẫu (patterns) như `open_3`, `half_3` được tham khảo từ các repository Gomoku AI phổ biến trên GitHub. *(Toàn bộ logic sau đó đã được viết lại trong `CaroEvaluator` để thích ứng với luật "chỉ cần 4 quân liên tiếp" và "không tính chặn 2 đầu").*
- **Kiến trúc PyGame GUI:** Cấu trúc vòng lặp hiển thị lưới bàn cờ (Grid-based board game) và xử lý sự kiện click chuột được học hỏi từ tài liệu chuẩn của `pygame-ce` và một số tutorial làm game cờ caro cơ bản trên YouTube/GitHub.

*(Lưu ý: Các nguồn tham khảo chỉ đóng vai trò định hướng tư duy giải thuật. Toàn bộ mã nguồn cốt lõi trong `src/ai.py` và `src/board.py` đều được lập trình lại hoàn toàn từ đầu để đáp ứng sát nhất yêu cầu cụ thể của môn học).*

---

## 15. CÀI ĐẶT VÀ CHẠY CHƯƠNG TRÌNH

### 15.1 Yêu cầu hệ thống

- **Python:** 3.8 trở lên
- **Thư viện:** pygame-ce >= 2.5.0
- **Bộ nhớ:** ≥ 1 GB
- **Hệ điều hành:** Windows, macOS, Linux

### 15.2 Cài đặt thư viện

```bash
# Cài đặt pygame
pip install -r requirements.txt

# Hoặc cài đặt trực tiếp
pip install pygame-ce
```

### 15.3 Chạy chương trình

```bash
# Chạy giao diện đồ họa
python main.py

# Chạy benchmark
python benchmark/run_benchmark.py

# Chạy unit test
python -m pytest tests/test_board.py -v
```

### 15.4 Cách chơi
1. Chạy `python main.py`
2. Giao diện Pygame mở ra
3. Người chơi: Click chuột để đặt quân X
4. AI: Tự động đánh quân O sau 1-5 giây (tùy độ khó)
5. Trò chơi kết thúc khi có người thắng hoặc hòa

---

## 16. KẾT LUẬN

Dự án này cài đặt đầy đủ:
✓ Lớp Board biểu diễn trạng thái bàn cờ  
✓ Thuật toán Minimax (Easy mode)  
✓ Thuật toán Alpha-Beta Pruning (Hard mode)  
✓ Hàm đánh giá heuristic đa cấp độ  
✓ Tối ưu hóa với Zobrist Hashing & Transposition Table  
✓ Giao diện GUI và CLI  
✓ Unit test và Benchmark  

Cách biểu diễn trạng thái bàn cờ bằng ma trận số (0, 1, 2) là lựa chọn tối ưu về hiệu năng, đơn giản, và khả năng mở rộng.
