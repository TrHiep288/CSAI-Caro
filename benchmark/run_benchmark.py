# -*- coding: utf-8 -*-
"""
run_benchmark.py - Benchmark Minimax vs Alpha-Beta Pruning

Tạo 5 trạng thái bàn cờ khác nhau và chạy cả 2 thuật toán
với độ sâu 1, 2, 3 để so sánh hiệu năng.

Kết quả được lưu vào file CSV.
"""

import csv
import sys
import os
import io

if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Thêm thư mục gốc vào path để import
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.board import Board
from src.ai import CaroAI


# TẠO 5 TRẠNG THÁI BÀN CỜ

def create_test_boards():
    """Tạo 5 trạng thái bàn cờ hardcode để kiểm thử."""
    
    # ─ Trạng thái 1: Đầu ván (vài nước đầu) 
    board1 = Board(size=20)
    board1.make_move(10, 10, 1)  # X ở giữa
    board1.make_move(10, 11, 2)  # O cạnh X
    board1.make_move(9, 10, 1)
    board1.make_move(11, 10, 2)
    state1 = ("Đầu ván (4 nước)", board1)
    
    # ─ Trạng thái 2: Giữa ván (nhiều quân, thế trận cân bằng) 
    board2 = Board(size=20)
    for row, col, player in [
        (10, 10, 1), (10, 11, 1), (11, 10, 1), (12, 12, 1), (9, 9, 1), (9, 12, 1), (13, 9, 1),
        (10, 9, 2), (9, 10, 2), (11, 11, 2), (11, 12, 2), (13, 10, 2), (13, 11, 2), (10, 12, 2)
    ]:
        board2.make_move(row, col, player)
    state2 = ("Giữa ván (14 nước)", board2)
    
    # ─ Trạng thái 3: Máy có thể thắng ngay (3 quân liên tiếp) 
    board3 = Board(size=20)
    # O có 3 quân ngang: (10, 9), (10, 10), (10, 11)
    # Có thể thắng bằng cách đặt ở (10, 8) hoặc (10, 12)
    board3.make_move(10, 9, 2)
    board3.make_move(10, 10, 2)
    board3.make_move(10, 11, 2)
    board3.make_move(9, 10, 1)  # X đặt xa
    board3.make_move(11, 10, 1)
    state3 = ("Máy có 3 quân (có thể thắng)", board3)
    
    # ─ Trạng thái 4: Người có 3 quân ngắt quãng, máy cần chặn vào giữa
    board4 = Board(size=20)
    # X có 3 quân dọc: (9, 10), (10, 10), (12, 10) (trống ô 11, 10)
    # Máy phải chặn ở (11, 10) để X không tạo được 4 quân
    board4.make_move(9, 10, 1)
    board4.make_move(10, 10, 1)
    board4.make_move(12, 10, 1)
    board4.make_move(10, 9, 2)   
    board4.make_move(10, 11, 2)
    state4 = ("Người có 3 quân (cần chặn)", board4)
    
    # ─ Trạng thái 5: Hai bên đều tấn công (nhiều nước) 
    board5 = Board(size=20)
    moves = [
        (10, 10, 1), (10, 11, 2), (10, 9, 1), (9, 11, 2),
        (11, 10, 1), (9, 10, 2), (12, 10, 1), (8, 12, 2),
        (10, 8, 1), (11, 11, 2), (9, 9, 1), (11, 9, 2),
        (12, 11, 1), (8, 10, 2), (11, 12, 1), (10, 13, 2),
    ]
    for row, col, player in moves:
        if board5.is_valid_move(row, col):
            board5.make_move(row, col, player)
    state5 = ("Hai bên tấn công (16 nước)", board5)
    
    return [state1, state2, state3, state4, state5]


# CHẠY BENCHMARK

def run_benchmark():
    """Chạy benchmark trên 5 trạng thái với độ sâu 1, 2, 3."""
    
    test_boards = create_test_boards()
    depths = [1, 2, 3]
    algorithms = ["minimax", "alphabeta"]
    
    # Danh sách kết quả
    results = []
    
    print("="*100)
    print("BENCHMARK: MINIMAX vs ALPHA-BETA PRUNING")
    print("="*100)
    print()
    
    for state_name, board in test_boards:
        print(f"\n{'─'*100}")
        print(f"TRẠNG THÁI: {state_name}")
        print(f"{'─'*100}")
        
        for depth in depths:
            print(f"\n  Độ sâu: {depth}")
            print(f"  {'-'*96}")
            
            for algo in algorithms:
                # Tạo AI với mode được chọn
                ai = CaroAI(
                    depth=depth,
                    ai_player=2,  # Máy là O
                    smart_level=2,
                    mode=algo
                )
                
                # Chạy thuật toán
                best_move, score, nodes, exec_time = ai.get_best_move(board)
                
                # Lưu kết quả
                results.append({
                    'state': state_name,
                    'algorithm': algo,
                    'depth': depth,
                    'best_move': best_move,
                    'score': score,
                    'nodes_visited': nodes,
                    'execution_time': exec_time,
                })
                
                # In kết quả
                algo_display = "Minimax" if algo == "minimax" else "Alpha-Beta"
                print(f"    {algo_display:<15} | Move: {str(best_move):<12} | "
                      f"Score: {score:>10} | Nodes: {nodes:>8} | Time: {exec_time:>8.4f}s")
    
    print("\n" + "="*100)
    print("BENCHMARK HOÀN THÀNH")
    print("="*100)
    
    return results


# LƯU CSV

def save_results_to_csv(results, filename="benchmark/results.csv"):
    """Lưu kết quả vào file CSV."""
    
    # Đảm bảo thư mục tồn tại
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(
            f,
            fieldnames=['state', 'algorithm', 'depth', 'best_move', 'score', 
                       'nodes_visited', 'execution_time']
        )
        writer.writeheader()
        writer.writerows(results)
    
    print(f"\n✓ Kết quả đã được lưu vào: {filename}")


# IN BẢNG KẾT QUẢ

def print_table(results):
    """In bảng kết quả so sánh."""
    
    print("\n" + "="*150)
    print("BẢNG KẾT QUẢ BENCHMARK")
    print("="*150)
    
    # Header
    print(f"{'Trạng thái':<30} {'Thuật toán':<12} {'Depth':<6} {'Nước đi':<12} "
          f"{'Score':<12} {'Nodes':<10} {'Time (s)':<10}")
    print("-"*150)
    
    # Dữ liệu
    for result in results:
        print(f"{result['state']:<30} {result['algorithm']:<12} "
              f"{result['depth']:<6} {str(result['best_move']):<12} "
              f"{result['score']:<12} {result['nodes_visited']:<10} "
              f"{result['execution_time']:<10.4f}")
    
    print("="*150)


# PHÂN TÍCH HIỆU NĂNG

def analyze_performance(results):
    """Phân tích và so sánh hiệu năng giữa 2 thuật toán."""
    
    print("\n" + "="*100)
    print("PHÂN TÍCH HIỆU NĂNG")
    print("="*100)
    
    # Nhóm kết quả theo (state, depth)
    grouped = {}
    for r in results:
        key = (r['state'], r['depth'])
        if key not in grouped:
            grouped[key] = {}
        grouped[key][r['algorithm']] = r
    
    # So sánh từng nhóm
    for (state, depth), algos in sorted(grouped.items()):
        if 'minimax' in algos and 'alphabeta' in algos:
            mm = algos['minimax']
            ab = algos['alphabeta']
            
            # Tính toán
            nodes_reduction = ((mm['nodes_visited'] - ab['nodes_visited']) 
                              / mm['nodes_visited'] * 100) if mm['nodes_visited'] > 0 else 0
            speedup = (mm['execution_time'] / ab['execution_time']) if ab['execution_time'] > 0 else 0
            moves_agree = (mm['best_move'] == ab['best_move'])
            
            print(f"\n  {state} (Depth={depth}):")
            print(f"    • Nodes reduction: {nodes_reduction:.2f}% "
                  f"(Minimax: {mm['nodes_visited']} → Alpha-Beta: {ab['nodes_visited']})")
            print(f"    • Speedup factor: {speedup:.2f}x "
                  f"(Minimax: {mm['execution_time']:.4f}s → Alpha-Beta: {ab['execution_time']:.4f}s)")
            print(f"    • Moves agree: {'YES ✓' if moves_agree else 'NO ✗'}")


# MAIN

if __name__ == '__main__':
    print("Bắt đầu Benchmark Minimax vs Alpha-Beta Pruning...\n")
    
    # Chạy benchmark
    results = run_benchmark()
    
    # In bảng
    print_table(results)
    
    # Phân tích
    analyze_performance(results)
    
    # Lưu CSV
    save_results_to_csv(results)
    
    print("\n✓ Benchmark hoàn thành!")
