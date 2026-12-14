"""
Модуль юнит-тестов для проверки логики игры (класс GameLogic).
Проверяет корректность сравнения загаданного слова с введенным словом
для разных случаев: полное совпадение, отсутствие совпадений,
буквы не на своем месте и дубликаты букв.
"""

import unittest
import sys
import os

# Добавляем корневую папку проекта в путь импорта,
# чтобы тесты могли находить модуль src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.logic import GameLogic


class TestGameLogic(unittest.TestCase):
    """
    Набор тестов для статического метода check_word класса GameLogic.
    Проверяет правильность расстановки статусов букв:
    'correct' (зеленый), 'wrong_spot' (желтый), 'wrong' (серый).
    """

    def test_all_correct(self):
        """
        Тест проверяет случай, когда введенное слово полностью совпадает с загаданным.
        Все буквы должны получить статус 'correct'.
        """
        result = GameLogic.check_word("ПИТОН", "ПИТОН")
        self.assertEqual(result, ['correct', 'correct', 'correct', 'correct', 'correct'])

    def test_all_wrong(self):
        """
        Тест проверяет случай, когда в словах нет ни одной общей буквы.
        Все буквы должны получить статус 'wrong'.
        """
        # В словах "ПИТОН" и "СУМКА" нет ни одной общей буквы
        result = GameLogic.check_word("ПИТОН", "СУМКА")
        self.assertEqual(result, ['wrong', 'wrong', 'wrong', 'wrong', 'wrong'])

    def test_wrong_spot(self):
        """
        Тест проверяет случай, когда буквы присутствуют в загаданном слове,
        но стоят не на своих местах. Они должны получить статус 'wrong_spot'.
        """
        # Буквы Т, О, Н, И есть в "ПИТОН", но стоят на других местах
        result = GameLogic.check_word("ПИТОН", "ТОНИР")
        self.assertEqual(result, ['wrong_spot', 'wrong_spot', 'wrong_spot', 'wrong_spot', 'wrong'])

    def test_duplicates(self):
        """
        Тест проверяет корректную обработку повторяющихся букв (дубликатов).
        Каждая буква в загаданном слове может быть учтена только один раз.
        """
        # В "СЛОВО" две О (на 3 и 5 месте). В "ОКОЛО" три О и одна Л.
        # Две О совпадают точно (correct), Л есть на другом месте (wrong_spot),
        # первая О и К — отсутствуют/не на месте (wrong).
        result = GameLogic.check_word("СЛОВО", "ОКОЛО")
        self.assertEqual(result, ['wrong', 'wrong', 'correct', 'wrong_spot', 'correct'])


if __name__ == '__main__':
    unittest.main()