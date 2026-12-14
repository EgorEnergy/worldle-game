import unittest
import sys
import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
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
        # Принудительно ставим состояние PLAY
        self.game.state = "PLAY"
        self.game.secret_word = "ПИТОН"

        # Имитируем ввод букв П-И-Т-О-Н в сетку
        for letter in "ПИТОН":
            self.game.grid.add_letter(letter)

        # Вызываем метод проверки
        self.game.submit_guess()

        # Проверяем, что игра перешла в состояние END (победа)
        self.assertEqual(self.game.state, "END")
        self.assertIn("ПОБЕДА", self.game.message)


if __name__ == '__main__':
    unittest.main()