import unittest
from src.board import Board

class TestBoard(unittest.TestCase):
    def test_initial_board(self):
        board = Board()
        self.assertEqual(len(board.get_valid_moves()), 81)
        self.assertFalse(board.is_full())
        
    def test_make_move(self):
        board = Board()
        self.assertTrue(board.make_move(0, 0, 1))
        self.assertFalse(board.is_valid_move(0, 0))
        self.assertFalse(board.make_move(0, 0, 2))
        
    def test_check_winner_horizontal(self):
        board = Board()
        board.make_move(0, 0, 1)
        board.make_move(0, 1, 1)
        board.make_move(0, 2, 1)
        board.make_move(0, 3, 1)
        self.assertTrue(board.check_winner(1))
        
if __name__ == '__main__':
    unittest.main()
