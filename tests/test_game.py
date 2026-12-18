import unittest
import sys
import os

os.environ["SDL_VIDEODRIVER"] = "dummy" # работают на фоне без окна
import pygame

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.game import Game


class TestGame(unittest.TestCase):
    """Тестируем логику состояний внутри класса Game"""

    def setUp(self):
        """Создаем игру перед каждым тестом"""
        self.game = Game()

    def test_initial_state(self):
        """Игра должна начинаться с состояния SETUP"""
        self.assertEqual(self.game.state, "SETUP")

    def test_submit_correct_word(self):
        """Проверка победы при вводе правильного слова"""
        self.game.state = "PLAY"  # Принудительно ставим состояние PLAY
        self.game.secret_word = "ПИТОН"

        for letter in "ПИТОН": # Имитируем ввод букв П-И-Т-О-Н в сетку
            self.game.grid.add_letter(letter)
        self.game.submit_guess() # Вызываем метод проверки
        self.assertEqual(self.game.state, "END") # Проверяем, что игра перешла в состояние END (победа)
        self.assertIn("ПОБЕДА", self.game.message)

if __name__ == '__main__':
    unittest.main()