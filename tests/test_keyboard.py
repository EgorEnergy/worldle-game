import unittest
import sys
import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.keyboard import Keyboard, Button
from src.settings import *


class TestKeyboard(unittest.TestCase):
    """Тестируем экранную клавиатуру"""

    def setUp(self):
        pygame.init()

    def test_button_init(self):
        """Тест создания кнопки."""
        btn = Button("А", 10, 10, 40, 40)
        self.assertEqual(btn.text, "А")
        self.assertEqual(btn.color, DARK_GREY)

    def test_keyboard_clicks(self):
        """Тест обработки кликов мыши по клавиатуре."""
        kb = Keyboard()
        # Берем первую кнопку (букву "Й") и кликаем ровно в её центр
        btn_center = kb.buttons[0].rect.center
        result = kb.handle_click(btn_center)
        self.assertEqual(result, "Й")

        # Клик мимо кнопок
        result_empty = kb.handle_click((0, 0))
        self.assertIsNone(result_empty)

    def test_key_color_update(self):
        """Тест изменения цвета клавиш после попытки."""
        kb = Keyboard()
        guess = "ПИТОН"
        # Допустим, 'П' и 'И' правильные, 'Т' есть, 'О' есть, 'Н' нет
        results = ['correct', 'correct', 'wrong_spot', 'wrong_spot', 'wrong']
        kb.update_key_colors(guess, results)

        # Проверяем цвет кнопки 'П' (должен стать Зеленым)
        for btn in kb.buttons:
            if btn.text == "П":
                self.assertEqual(btn.color, GREEN)
            if btn.text == "Н":
                self.assertEqual(btn.color, GREY)


if __name__ == '__main__':
    unittest.main()