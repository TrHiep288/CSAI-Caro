# Caro AI - Trí tuệ Nhân tạo trong Game Caro

Đồ án môn học: Cơ sở Trí tuệ Nhân tạo (CSAI)
Thuật toán áp dụng: **Minimax** và **Alpha-Beta Pruning**.

---

## Hướng dẫn Cài đặt và Chạy chương trình

### 1. Yêu cầu hệ thống
- **Python:** Phiên bản 3.8 trở lên.
- **Thư viện:** `pygame-ce` (để chạy giao diện), `pytest` (để chạy kiểm thử).

### 2. Cài đặt thư viện
Mở Terminal/Command Prompt tại thư mục gốc của project (thư mục chứa file `main.py`) và chạy lệnh sau để cài đặt các dependency:
```bash
pip install -r requirements.txt
pip install pytest
```

### 3. Chạy Game (Giao diện đồ họa)
Để mở giao diện chính của trò chơi, chạy lệnh:
```bash
python main.py
```
**Các tính năng trên giao diện:**
- **Người vs AI:** Bạn có thể tinh chỉnh Độ khó (Dễ/Vừa/Khó), Thuật toán cốt lõi (Minimax/Alpha-Beta) và Quyền đi trước.
- **Người vs Người:** Chế độ 2 người chơi offline trên cùng một màn hình.

### 4. Chạy Benchmark So sánh Thuật toán
Dự án có sẵn một tệp script độc lập dùng để chứng minh hiệu năng ưu việt của Alpha-Beta Pruning so với Minimax truyền thống thông qua 5 kịch bản thế cờ được thiết lập sẵn.

Chạy lệnh sau để bắt đầu đo lường:
```bash
python benchmark/run_benchmark.py
```
- **Kết quả hiển thị:** Chi tiết số trạng thái (nodes) đã duyệt, tổng thời gian suy nghĩ và điểm số tại từng độ sâu (Depth 1, 2, 3) sẽ được in trực tiếp ra Terminal.
- **Kết xuất dữ liệu:** Sau khi chạy xong, dữ liệu sẽ tự động được lưu dưới dạng bảng vào file `benchmark/results.csv`.

### 5. Tài liệu Báo cáo
Toàn bộ lý thuyết, cách thiết lập hàm lượng giá (Heuristic), và giải thích chi tiết bảng kết quả thực nghiệm đã được đóng gói cẩn thận trong file báo cáo:
 => Mở file **`report.pdf`** để đọc báo cáo đồ án.

---

## Cấu trúc dự án
- `main.py`: File khởi chạy Game.
- `src/ai.py`: Não bộ của máy (chứa logic Minimax, Alpha-Beta, Transposition Table).
- `src/evaluator.py`: Chứa hàm Heuristic chấm điểm tình thế bàn cờ.
- `src/gui_pygame.py`: Xử lý giao diện người dùng và vòng lặp Game.
- `benchmark/`: Tệp tin phục vụ việc Benchmark hiệu năng.
- `assets/`: Thư mục chứa hình ảnh giao diện.
