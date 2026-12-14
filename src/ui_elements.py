"""
Модуль элементов пользовательского интерфейса (UI).
Здесь применяются принципы ООП из лекций:
- Абстракция (базовый класс UIElement скрывает общие детали прямоугольника)
- Наследование и вызов super() (Cell и TextInput наследуют UIElement)
- Инкапсуляция (Grid управляет клетками только через свои методы)
- Полиморфизм (у разных классов одинаковый метод draw(), но рисуют они по-разному)
- Магические методы (__init__, __str__, __len__)
"""

import pygame
from src.settings import *


class UIElement:
    """
    Базовый (родительский) класс для всех элементов интерфейса.
    Содержит общий атрибут rect (прямоугольник с координатами и размерами)
    """

    def __init__(self, x: int, y: int, w: int, h: int):
        # Создаем прямоугольник pygame.Rect с координатами левого верхнего угла и размерами.
        # Это позволяет удобно проверять границы и клики мыши (collidepoint)
        self.rect = pygame.Rect(x, y, w, h)

    def __str__(self) -> str:
        # Магический метод __str__ вызывается автоматически при print(obj)
        # и возвращает красивое текстовое представление объекта
        return (
            f"{self.__class__.__name__}"
            f"(x={self.rect.x}, y={self.rect.y}, "
            f"w={self.rect.width}, h={self.rect.height})"
        )


class Cell(UIElement):
    """
    Класс одной клетки на игровом поле
    Наследуется от UIElement, чтобы не дублировать создание pygame.Rect
    """

    def __init__(self, x: int, y: int, size: int):
        # Вызываем конструктор родительского класса через super() (как в 4_OOP.pdf).
        # Передаем x, y, а ширину и высоту берем одинаковыми (size), т.к. клетка квадратная.
        super().__init__(x, y, size, size)

        self.letter = "" # Введенная буква (по умолчанию пусто)
        self.color = LIGHT_GREY # Цвет фона клетки (по умолчанию светло-серый)
        self.text_color = BLACK # Цвет буквы внутри клетки

    def __str__(self) -> str:
        return f"Cell('{self.letter}')" # Удобное представление клетки при отладке или печати

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """
        Отрисовывает клетку и букву внутри нее на переданном экране
        """
        # Рисуем фон клетки с закругленными углами (border_radius=5).
        pygame.draw.rect(screen, self.color, self.rect, border_radius=5)

        # Если в клетке есть буква — рисуем текст по центру
        if self.letter:
            text_surface = font.render(self.letter, True, self.text_color)
            text_rect = text_surface.get_rect(center=self.rect.center)
            screen.blit(text_surface, text_rect)


class Grid:
    """
    Класс игровой сетки (5 колонок на 6 строк)
    Управляет всеми клетками и курсором ввода (current_row, current_col)
    """

    def __init__(self):
        self.cells = [] # Двумерный список: строки -> клетки
        self.current_row = 0 # Номер текущей строки, куда пишет игрок (0..5)
        self.current_col = 0  # Позиция курсора в текущей строке (0..4)

        # Создаем сетку с помощью вложенных циклов for (как в 3_Git_tsikly_import.pdf).
        for row in range(GRID_ROWS):
            row_cells = []
            for col in range(GRID_COLS):
                # Вычисляем экранные координаты каждой клетки по сетке.
                x = GRID_START_X + col * (CELL_SIZE + CELL_MARGIN)
                y = GRID_START_Y + row * (CELL_SIZE + CELL_MARGIN)
                row_cells.append(Cell(x, y, CELL_SIZE))
            self.cells.append(row_cells)

    def __len__(self) -> int:
        """
        Магический метод __len__ позволяет вызывать len(grid)
        и возвращает общее количество клеток в сетке (6 * 5 = 30).
        """
        return GRID_ROWS * GRID_COLS

    def add_letter(self, letter: str):
        """Добавляет букву в текущую позицию (если строка не заполнена до конца)."""
        if self.current_col < GRID_COLS:
            self.cells[self.current_row][self.current_col].letter = letter
            self.current_col += 1

    def remove_letter(self):
        """Удаляет последнюю введенную букву (обработка Backspace)"""
        if self.current_col > 0:
            self.current_col -= 1
            self.cells[self.current_row][self.current_col].letter = ""

    def get_current_guess(self) -> str:
        """Собирает и возвращает слово из букв текущей строки"""
        return "".join([cell.letter for cell in self.cells[self.current_row]])

    def update_colors(self, result_list: list[str]):
        """
        Красит клетки текущей строки по результатам проверки и переводит курсор на след. строку
        result_list содержит статусы: 'correct', 'wrong_spot' или 'wrong'
        """
        for col in range(GRID_COLS):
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

        # Переходим к следующей строке для новой попытки
        self.current_row += 1
        self.current_col = 0

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Отрисовывает все клетки сетки"""
        for row in self.cells:
            for cell in row:
                cell.draw(screen, font)


class TextInput(UIElement):
    """
    Класс поля ввода для начального экрана (когда пользователь загадывает слово).
    Наследуется от UIElement, использует super().
    """

    def __init__(self, x: int, y: int, w: int, h: int):
        super().__init__(x, y, w, h)
        self.text = "" # Введенный текст
        self.active = True # Флаг активности поля

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """
        Обрабатывает нажатия клавиш в поле ввода
        Возвращает введенное слово при нажатии Enter, иначе None
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                # Удаляем последний символ
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                # Пользователь нажал Enter — возвращаем слово
                return self.text
            else:
                # Добавляем только буквы, пока длина меньше 5
                if len(self.text) < 5 and event.unicode.isalpha():
                    self.text += event.unicode.upper()
        return None

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Рисует рамку поля ввода и сам набранный текст"""
        pygame.draw.rect(screen, BLACK, self.rect, 2, border_radius=5)
        text_surface = font.render(self.text, True, BLACK)
        screen.blit(text_surface, (self.rect.x + 15, self.rect.y + 10))