# Caro AI - Cờ Caro (Gomoku 4 quân)

## Giới thiệu
Dự án game cờ Caro 9x9 với luật 4 quân thắng (không áp dụng luật chặn 2 đầu).

## Cấu trúc dự án
- `src/`: Mã nguồn chính của trò chơi.
  - `board.py`: Chứa class Board xử lý logic của bàn cờ.
  - `game.py`: Chứa class Game điều phối lượt chơi và vòng lặp trò chơi.
  - `ui.py`: Các hàm in bàn cờ và lấy nước đi từ người chơi.
  - `ai.py`: Nơi chứa thuật toán Minimax / Alpha-beta (Giai đoạn 2).
  - `evaluator.py`: Hàm đánh giá bàn cờ cho AI (Giai đoạn 2).
- `tests/`: Thư mục chứa unit test.
- `benchmark/`: Các script đo hiệu năng của AI.

## Cách chạy trò chơi
Chạy file `main.py` ở chế độ console:
```bash
python main.py
```
