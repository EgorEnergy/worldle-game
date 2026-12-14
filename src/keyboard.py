"""
Модуль экранной клавиатуры.
Использует наследование: класс Button наследуется от UIElement из ui_elements.py
и вызывает родительский __init__ через super()
"""

import pygame
from src.settings import *
from src.ui_elements import UIElement


class Button(UIElement):
    """
    Класс одной кнопки на экранной клавиатуре
    Наследует прямоугольник (self.rect) от UIElement
    """

    def __init__(self, text: str, x: int, y: int, w: int, h: int):
        # Вызов конструктора родительского класса UIElement (принцип DRY и super())
        super().__init__(x, y, w, h)
        self.text = text # Надпись на кнопке буква или ВВОД/<-
        self.color = DARK_GREY  # Цвет кнопки по умолчанию
        self.text_color = WHITE  # Цвет текста на кнопке

    def __str__(self) -> str:
        return f"Button('{self.text}')" # Магический метод для красивого вывода кнопки

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Отрисовывает кнопку и центрирует текст внутри нее"""
        pygame.draw.rect(screen, self.color, self.rect, border_radius=5)
        text_surface = font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class Keyboard:
    """
    Класс виртуальной клавиатуры с русской раскладкой.
    Хранит список кнопок и обрабатывает клики мыши.
    """

    def __init__(self):
        self.buttons = [] # Список объектов Button
        # Строки букв русской раскладки
        self.rows = [
            "ЙЦУКЕНГШЩЗХЪ",
            "ФЫВАПРОЛДЖЭ",
            "ЯЧСМИТЬБЮ"
        ]
        self.create_buttons()

    def create_buttons(self):
        """
        Автоматически рассчитывает координаты и создает кнопки для каждой буквы,
        а также добавляет служебные кнопки ВВОД Enter и <- Backspace
        """
        for row_idx, row_text in enumerate(self.rows):
            # Вычисляем общую ширину ряда, чтобы отцентрировать его по горизонтали
            row_width = len(row_text) * (KEY_WIDTH + KEY_MARGIN) - KEY_MARGIN
            start_x = (WIDTH - row_width) // 2

            for col_idx, letter in enumerate(row_text):
                x = start_x + col_idx * (KEY_WIDTH + KEY_MARGIN)
                y = KEY_START_Y + row_idx * (KEY_HEIGHT + KEY_MARGIN)
                self.buttons.append(Button(letter, x, y, KEY_WIDTH, KEY_HEIGHT))

        # Координата Y для нижнего ряда со служебными кнопками
        enter_y = KEY_START_Y + 2 * (KEY_HEIGHT + KEY_MARGIN)

        # Кнопка ВВОД (справа внизу)
        self.buttons.append(Button("ВВОД", WIDTH - 75, enter_y, 65, KEY_HEIGHT))
        # Кнопка удаления/Backspace (слева внизу)
        self.buttons.append(Button("<-", 10, enter_y, 65, KEY_HEIGHT))

    def handle_click(self, pos: tuple[int, int]) -> str | None:
        """
        Проверяет, попал ли клик мыши (pos) в какую-либо кнопку.
        Возвращает 'BACKSPACE', 'ENTER', саму букву или None, если клик мимо.
        """
        for btn in self.buttons:
            if btn.rect.collidepoint(pos):
                if btn.text == "<-":
                    return "BACKSPACE"
                elif btn.text == "ВВОД":
                    return "ENTER"
                return btn.text
        return None

    def update_key_colors(self, guess_word: str, result_list: list[str]):
        """
        Подсвечивает кнопки клавиатуры после проверки слова
        Приоритет цветов: Зеленый > Желтый > Серый
        """
        for i, letter in enumerate(guess_word):
            status = result_list[i]
            for btn in self.buttons:
                if btn.text == letter:
                    if status == 'correct':
                        btn.color = GREEN
                    elif status == 'wrong_spot' and btn.color != GREEN:
                        btn.color = YELLOW
                    elif status == 'wrong' and btn.color not in [GREEN, YELLOW]:
                        btn.color = GREY

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Отрисовывает все кнопки клавиатуры"""
        for btn in self.buttons:
            btn.draw(screen, font)