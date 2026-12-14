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
        # Прямоугольник Pygame: координаты левого верхнего угла + ширина/высота
        self.rect = pygame.Rect(x, y, w, h)

    def __str__(self) -> str:
        # Магический метод: вызывается автоматически при print(obj)
        return (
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
        # Тень под кнопкой для объёма
        shadow = self.rect.move(0, 3)
        pygame.draw.rect(screen, (10, 13, 24), shadow, border_radius=10)

        # Цвет фона: если active — акцентный, иначе переданный
        color = ACCENT if active else self.bg_color
        pygame.draw.rect(screen, color, self.rect, border_radius=10)

        # Тонкая рамка
        border_color = ACCENT_HOVER if active else CARD_BORDER
        pygame.draw.rect(screen, border_color, self.rect, 1, border_radius=10)

        # Текст по центру
        surf = font.render(self.text, True, self.text_color)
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
        # Вызов родительского конструктора через super()
        super().__init__(x, y, size, size)
        self.letter = "" # Введённая буква
        self.color = LIGHT_GREY # Цвет фона клетки
        self.text_color = BLACK # Цвет буквы

    def __str__(self) -> str:
        return f"Cell('{self.letter}')"

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Отрисовка клетки: тень, фон, рамка, буква по центру."""
        # Небольшая тень
        shadow = self.rect.move(0, 3)
        pygame.draw.rect(screen, (10, 13, 24), shadow, border_radius=10)

        # Фон клетки
        pygame.draw.rect(screen, self.color, self.rect, border_radius=10)

        # Рамка (чуть светлее фона)
        border = CARD_BORDER if self.color == LIGHT_GREY else WHITE
        pygame.draw.rect(screen, border, self.rect, 1, border_radius=10)

        # Буква по центру, если она есть
        if self.letter:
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

        # Динамически центрируем сетку по горизонтали под выбранную длину слова
        total_width = cols * CELL_SIZE + (cols - 1) * CELL_MARGIN
        start_x = (WIDTH - total_width) // 2
        start_y = GRID_START_Y

        # Создаём клетки вложенными циклами
        for row in range(rows):
            row_cells = []
            for col in range(cols):
                x = start_x + col * (CELL_SIZE + CELL_MARGIN)
                y = start_y + row * (CELL_SIZE + CELL_MARGIN)
                row_cells.append(Cell(x, y, CELL_SIZE))
            self.cells.append(row_cells)

    def __len__(self) -> int:
        # Магический метод: len(grid) вернёт общее число клеток
        return self.rows * self.cols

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

    def get_current_guess(self) -> str:
        """Возвращает набранное слово в текущей строке."""
        return "".join([cell.letter for cell in self.cells[self.current_row]])

    def update_colors(self, result_list: list[str]):
        """Красит клетки строки по статусам и переводит курсор на следующую строку."""
        for col in range(self.cols):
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
        self.max_len = max_len  # Максимальная длина слова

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
                # Добавляем только буквы, не превышая max_len
                if len(self.text) < self.max_len and event.unicode.isalpha():
                    self.text += event.unicode.upper()
        return None

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Рисует поле ввода в стиле карточки."""
        # Фон поля
        pygame.draw.rect(screen, NAV_BG, self.rect, border_radius=10)
        pygame.draw.rect(screen, ACCENT, self.rect, 2, border_radius=10) # Акцентная рамка
        text_surface = font.render(self.text, True, WHITE)  # Текст по центру
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)