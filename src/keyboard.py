"""
Модуль экранной клавы
Позволяет игроку вводить слова с помощью мыши
"""
import pygame
from src.settings import *


class Button:
    """Класс одной кнопки на клаве"""

    def __init__(self, text: str, x: int, y: int, w: int, h: int):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)
        self.color = DARK_GREY
        self.text_color = WHITE

    # добавлен параметр mouse_pos и подсветка при наведении
    def draw(self, screen: pygame.Surface, font: pygame.font.Font, mouse_pos=None):
        """Отрисовка кнопки с hover-эффектом (подсветка при наведении)"""
        color = self.color # локальная переменная для цвета

        # если мышь над кнопкой - осветляем фон на 30 единиц
        if mouse_pos and self.rect.collidepoint(mouse_pos):
            color = tuple(min(255, c + 30) for c in self.color)

        pygame.draw.rect(screen, color, self.rect, border_radius=5) # self.color -> color
        text_surface = font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

class Keyboard:
    """
    Класс всей клавы
    Генерит кнопки и хранит их в списке
    """

    def __init__(self):
        self.buttons = []
        self.enabled = True # флаг активности клавиатуры (для защиты от кликов после END)
        self.rows = [
            "ЙЦУКЕНГШЩЗХЪ",
            "ФЫВАПРОЛДЖЭ",
            "ЯЧСМИТЬБЮ"
        ]
        self.create_buttons()

    def create_buttons(self):
        """Автоматом создает кнопки по заданным строкам"""
        for row_idx, row_text in enumerate(self.rows):
            row_width = len(row_text) * (KEY_WIDTH + KEY_MARGIN) - KEY_MARGIN # выч ширину строки, чтобы отцентрировать её
            start_x = (WIDTH - row_width) // 2

            for col_idx, letter in enumerate(row_text):
                x = start_x + col_idx * (KEY_WIDTH + KEY_MARGIN)
                y = KEY_START_Y + row_idx * (KEY_HEIGHT + KEY_MARGIN)
                self.buttons.append(Button(letter, x, y, KEY_WIDTH, KEY_HEIGHT))

        enter_y = KEY_START_Y + 2 * (KEY_HEIGHT + KEY_MARGIN) # add кнопки ВВОД Enter и BACKSPACE стрелка
        self.buttons.append(Button("ВВОД", WIDTH - 75, enter_y, 65, KEY_HEIGHT))
        self.buttons.append(Button("<-", 10, enter_y, 65, KEY_HEIGHT))

    def handle_click(self, pos: tuple[int, int]) -> str | None:
        """
        Проверка, попал ли клик мыши по какой-то кнопке
        Возврат текста кнопки или спец-код (ENTER, BACKSPACE)
        """

        if not self.enabled: # если клава отключена - игнор клик
            return None

        for btn in self.buttons:
            if btn.rect.collidepoint(pos): # collidepoint проверяет, находится ли точка внутри прямоугольника
                if btn.text == "<-":
                    return "BACKSPACE"
                elif btn.text == "ВВОД":
                    return "ENTER"
                return btn.text
        return None

    def update_key_colors(self, guess_word: str, result_list: list[str]):
        """
        Обновляет цвета кнопок на клаве в зависимости от введенного слова
        Это улучшение интерфейса, чтобы игрок видел, какие буквы уже юзанные
        """
        for i, letter in enumerate(guess_word):
            status = result_list[i]
            for btn in self.buttons: # поиск кнопки с такой буквой
                if btn.text == letter:
                    if status == 'correct': # логика приоритета цветов: green - yellow - grey
                        btn.color = GREEN
                    elif status == 'wrong_spot' and btn.color != GREEN:
                        btn.color = YELLOW
                    elif status == 'wrong' and btn.color not in [GREEN, YELLOW]:
                        btn.color = GREY

    def reset(self):
        """Сбрасывает цвета всех кнопок в исходное состояние (без пересоздания объектов)"""
        for btn in self.buttons:
            btn.color = DARK_GREY
            btn.text_color = WHITE
        self.enabled = True

    def draw(self, screen: pygame.Surface, font: pygame.font.Font): # получаем позицию мыши и передаём в каждую кнопку
        """Отрисовывает все кнопки с учётом наведения мыши"""
        mouse_pos = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.draw(screen, font, mouse_pos) #добавлен 3-й аргумент

