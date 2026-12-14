import unittest
import sys
import os

# Включаем невидимый режим для Pygame, чтобы тесты работали без экрана
os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.ui_elements import Cell, Grid, TextInput
from src.settings import *


class TestUIElements(unittest.TestCase):
    """Тестируем клетки, сетку и поле ввода"""

    def setUp(self):
        """Выполняется ПЕРЕД каждым тестом"""
        pygame.init() # Pygame нужно инициализировать для создания Rect

    def test_cell_init(self):
        """Тест создания клетки"""
        cell = Cell(10, 20, 60)
        self.assertEqual(cell.letter, "")
        self.assertEqual(cell.rect.x, 10)
        self.assertEqual(cell.rect.y, 20)
        self.assertEqual(cell.rect.width, 60)

    def test_grid_add_remove(self):
        """Тест добавления и удаления букв в сетке"""
        grid = Grid()
        grid.add_letter("А")
        grid.add_letter("Б")
        self.assertEqual(grid.get_current_guess(), "АБ")

        grid.remove_letter()
        self.assertEqual(grid.get_current_guess(), "А")

    def test_text_input(self):
        """Тест поля ввода"""
        t_input = TextInput(0, 0, 100, 50)
        # Эмулируем нажатие клавиши "А"
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, unicode="А")
        t_input.handle_event(event)
        self.assertEqual(t_input.text, "А")


if __name__ == '__main__':
    unittest.main()