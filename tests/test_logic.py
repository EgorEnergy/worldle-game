
import unittest
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.logic import GameLogic

class TestGameLogic(unittest.TestCase):
    """Тестируем сравнение слов"""

    def test_all_correct(self):
        """Все буквы на своих местах"""
        result = GameLogic.check_word("ПИТОН", "ПИТОН")
        self.assertEqual(result, ['correct', 'correct', 'correct', 'correct', 'correct'])

    def test_all_wrong(self):
        """Ни одной правильной буквы"""
        result = GameLogic.check_word("ПИТОН", "СУМКА")
        self.assertEqual(result, ['wrong_spot', 'wrong_spot', 'wrong_spot', 'wrong_spot', 'wrong'])

    def test_wrong_spot(self):
        """Буквы есть, но не на своих местах"""
        # В "ТОНИР" буквы Т, О, Н, И есть в "ПИТОН", но стоят на других местах
        result = GameLogic.check_word("ПИТОН", "ТОНИР")
        self.assertEqual(result, ['wrong', 'wrong_spot', 'wrong', 'wrong_spot', 'wrong'])

    def test_duplicates(self):
        """Проверка на дубликаты букв (редкий случай)"""
        # В "СЛОВО" две О (на 3 и 5 местах). В "ОКОЛО" три О.
        # Две О совпадают точно (3 и 5), а первая О остается без пары.
        result = GameLogic.check_word("СЛОВО", "ОКОЛО")
        self.assertEqual(result, ['wrong', 'wrong', 'correct', 'wrong', 'correct'])

if __name__ == '__main__':
    unittest.main()