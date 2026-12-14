# -*- coding: utf-8 -*-
"""
Модуль экранной клавиатуры.
Button наследуется от UIElement, использует super().
Обновлён визуальный стиль под премиальную тёмную тему.
"""

import pygame
from src.settings import *
from src.ui_elements import UIElement


class Button(UIElement):
    """
    Кнопка на экранной клавиатуре.
    Наследует прямоугольник self.rect от UIElement.
    """

    def __init__(self, text: str, x: int, y: int, w: int, h: int):
        super().__init__(x, y, w, h)
        self.text = text
        self.color = DARK_GREY
        self.text_color = WHITE

    def __str__(self) -> str:
        return f"Button('{self.text}')"

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Рисует кнопку с тенью, фоном, рамкой и текстом по центру."""
        shadow = self.rect.move(0, 2) # Тень
        pygame.draw.rect(screen, (10, 13, 24), shadow, border_radius=8)

        # Основной фон кнопки (меняется при подсветке букв)
        pygame.draw.rect(screen, self.color, self.rect, border_radius=8)

        # Тонкая рамка для премиального вида
        border_color = CARD_BORDER if self.color == DARK_GREY else WHITE
        pygame.draw.rect(screen, border_color, self.rect, 1, border_radius=8)

        # Текст
        text_surface = font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class Keyboard:
    """
    Экранная клавиатура с русской раскладкой.
    Хранит список кнопок и обрабатывает клики.
    """

    def __init__(self):
        self.buttons = []
        self.rows = [
            "ЙЦУКЕНГШЩЗХЪ",
            "ФЫВАПРОЛДЖЭ",
            "ЯЧСМИТЬБЮ"
        ]
        self.create_buttons()

    def create_buttons(self):
        """Создаёт кнопки букв и служебные кнопки ВВОД / <-."""
        for row_idx, row_text in enumerate(self.rows):
            row_width = len(row_text) * (KEY_WIDTH + KEY_MARGIN) - KEY_MARGIN
            start_x = (WIDTH - row_width) // 2
            for col_idx, letter in enumerate(row_text):
                x = start_x + col_idx * (KEY_WIDTH + KEY_MARGIN)
                y = KEY_START_Y + row_idx * (KEY_HEIGHT + KEY_MARGIN)
                self.buttons.append(Button(letter, x, y, KEY_WIDTH, KEY_HEIGHT))

        enter_y = KEY_START_Y + 2 * (KEY_HEIGHT + KEY_MARGIN)
        # Кнопка ВВОД
        self.buttons.append(Button("ВВОД", WIDTH - 78, enter_y, 68, KEY_HEIGHT))
        # Кнопка удаления
        self.buttons.append(Button("<-", 10, enter_y, 68, KEY_HEIGHT))

    def handle_click(self, pos: tuple[int, int]) -> str | None:
        """Возвращает код нажатой кнопки: 'BACKSPACE', 'ENTER', букву или None."""
        for btn in self.buttons:
            if btn.rect.collidepoint(pos):
                if btn.text == "<-":
                    return "BACKSPACE"
                elif btn.text == "ВВОД":
                    return "ENTER"
                return btn.text
        return None

    def update_key_colors(self, guess_word: str, result_list: list[str]):
        """Обновляет цвета клавиш. Приоритет: GREEN > YELLOW > GREY."""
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
        """Рисует все кнопки клавиатуры."""
        for btn in self.buttons:
            btn.draw(screen, font)