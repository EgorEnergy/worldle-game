"""
Модуль элементов пользовательского интерфейса (UI).
Реализованы принципы ООП:
- Абстракция: UIElement задаёт общий прямоугольник rect.
- Наследование и super(): Cell, TextInput, StyledButton наследуют UIElement.
- Инкапсуляция: Grid скрывает двумерный массив клеток за методами.
- Полиморфизм: у разных классов свой draw().
- Магические методы: __init__, __str__, __len__.
"""

import pygame
from src.settings import *


class UIElement:
    """
    Базовый (родительский) класс для всех элементов интерфейса.
    Хранит общий атрибут self.rect.
    """

    def __init__(self, x: int, y: int, w: int, h: int):
        # Прямоугол Pygame: коорды левого верхнего угла + ширина/высота
        self.rect = pygame.Rect(x, y, w, h) # общий прямоугольник

    def __str__(self) -> str:
        return ( # Магический метод: вызывается автоматически при print(obj)
            f"{self.__class__.__name__}"
            f"(x={self.rect.x}, y={self.rect.y}, "
            f"w={self.rect.width}, h={self.rect.height})"
        )

class StyledButton(UIElement):
    """
    Стилизованная кнопка для навигации, выбора длины слова и действий.
    Наследуется от UIElement и использует super().
    """

    def __init__(self, text: str, x: int, y: int, w: int, h: int,
                 bg_color=DARK_GREY, text_color=WHITE):
        super().__init__(x, y, w, h)
        self.text = text
        self.bg_color = bg_color
        self.text_color = text_color

    def __str__(self) -> str:
        return f"StyledButton('{self.text}')"

    def draw(self, screen: pygame.Surface, font: pygame.font.Font, active: bool = False):
        """Рисует кнопку с тенью, рамкой и активным состоянием."""
        shadow = self.rect.move(0, 3) # Тень под кнопкой для объёма
        pygame.draw.rect(screen, (10, 13, 24), shadow, border_radius=10)

        color = ACCENT if active else self.bg_color # Цвет фона: если active - акцентный, иначе переданный
        pygame.draw.rect(screen, color, self.rect, border_radius=10)

        border_color = ACCENT_HOVER if active else CARD_BORDER # Тонкая рамка
        pygame.draw.rect(screen, border_color, self.rect, 1, border_radius=10)

        surf = font.render(self.text, True, self.text_color) # Текст по центру
        rect = surf.get_rect(center=self.rect.center)
        screen.blit(surf, rect)

    def is_clicked(self, pos: tuple[int, int]) -> bool:
        """Проверяет, попал ли клик мыши внутрь кнопки."""
        return self.rect.collidepoint(pos)


class Cell(UIElement):
    """
    Одна клетка игрового поля.
    Наследуется от UIElement.
    """

    def __init__(self, x: int, y: int, size: int):
        super().__init__(x, y, size, size) # Вызов родительского конструктора MRO resolution order
        self.letter = "" # Введённая буква
        self.color = LIGHT_GREY # Цвет фона клетки
        self.text_color = BLACK # Цвет буквы

    def __str__(self) -> str:
        return f"Cell('{self.letter}')"

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Отрисовка клетки: тень, фон, рамка, буква по центру."""
        shadow = self.rect.move(0, 3) # Небольшая тень
        pygame.draw.rect(screen, (10, 13, 24), shadow, border_radius=10)
        pygame.draw.rect(screen, self.color, self.rect, border_radius=10) # Фон клетки
        border = CARD_BORDER if self.color == LIGHT_GREY else WHITE # Рамка (чуть светлее фона)
        pygame.draw.rect(screen, border, self.rect, 1, border_radius=10)

        if self.letter: # Буква по центру, если она есть
            text_surface = font.render(self.letter, True, self.text_color)
            text_rect = text_surface.get_rect(center=self.rect.center)
            screen.blit(text_surface, text_rect)


class Grid:
    """
    Игровая сетка. Поддерживает динамическое число колонок (4, 5, 6...).
    По умолчанию cols=GRID_COLS (5) для обратной совместимости с тестами.
    """

    def __init__(self, cols: int = GRID_COLS, rows: int = GRID_ROWS):
        self.cols = cols
        self.rows = rows
        self.cells = []
        self.current_row = 0
        self.current_col = 0

        total_width = cols * CELL_SIZE + (cols - 1) * CELL_MARGIN # Динамич центр сетку по гориз под выбр длину слова
        start_x = (WIDTH - total_width) // 2
        start_y = GRID_START_Y

        for row in range(rows): # Создаём клетки вложенными циклами
            row_cells = []
            for col in range(cols):
                x = start_x + col * (CELL_SIZE + CELL_MARGIN)
                y = start_y + row * (CELL_SIZE + CELL_MARGIN)
                row_cells.append(Cell(x, y, CELL_SIZE))
            self.cells.append(row_cells)

    def __len__(self) -> int:
        return self.rows * self.cols # Магический метод: len(grid) вернёт общее число клеток

    def add_letter(self, letter: str):
        """Добавляет букву в текущую строку."""
        if self.current_col < self.cols:
            self.cells[self.current_row][self.current_col].letter = letter
            self.current_col += 1

    def remove_letter(self):
        """Удаляет последнюю букву (Backspace)."""
        if self.current_col > 0:
            self.current_col -= 1
            self.cells[self.current_row][self.current_col].letter = ""

    def get_current_guess(self) -> str: # собирается итоговое слово
        """Возвращает набранное слово в текущей строке."""
        return "".join([cell.letter for cell in self.cells[self.current_row]])
    # Он берёт текущую строку self.current_row, собирает буквы всех клеток этой строки в одну строку и возвращает её.
    # Вызывается этот метод в Game.submit_guess() src/game

    def update_colors(self, result_list: list[str]):
        """Красит клетки строки по статусам и переводит курсор на следующую строку."""
        for col in range(self.cols): # подсветка букв
            status = result_list[col]
            cell = self.cells[self.current_row][col]
            if status == 'correct':
                cell.color = GREEN
                cell.text_color = WHITE
            elif status == 'wrong_spot':
                cell.color = YELLOW
                cell.text_color = WHITE
            else:
                cell.color = GREY
                cell.text_color = WHITE

        self.current_row += 1
        self.current_col = 0

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Отрисовывает все клетки сетки."""
        for row in self.cells:
            for cell in row:
                cell.draw(screen, font)


class TextInput(UIElement):
    """
    Поле ввода секретного слова на старте.
    Поддерживает динамическую максимальную длину max_len.
    """

    def __init__(self, x: int, y: int, w: int, h: int, max_len: int = 5):
        super().__init__(x, y, w, h)
        self.text = ""
        self.active = True
        self.max_len = max_len # Макс длина слова

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """
        Обрабатывает нажатия клавиш.
        Возвращает слово при Enter, иначе None.
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                return self.text
            else:
                if len(self.text) < self.max_len and event.unicode.isalpha(): # Добавляем только буквы, не превышая max_len
                    self.text += event.unicode.upper()
        return None

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Рисует поле ввода в стиле карточки."""
        pygame.draw.rect(screen, NAV_BG, self.rect, border_radius=10) # Фон поля
        pygame.draw.rect(screen, ACCENT, self.rect, 2, border_radius=10) # Акцентная рамка
        text_surface = font.render(self.text, True, WHITE)  # Текст по центру
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)