"""
Модуль с элементами польз интерфейса UI
Содержит классы для отрисовки сетки, клеток и поля ввода
"""
import pygame
from src.settings import *

class Cell:
    """
    Класс одной клетки на поле игры
    Отвечает за хранение буквы, цвета и отрисовку квадратов
    """

    def __init__(self, x: int, y: int, size: int): # pygame.Rect создает прямоугольник с координатами и размерами
        self.rect = pygame.Rect(x, y, size, size)
        self.letter = "" # по умолчанию буквы нет
        self.color = LIGHT_GREY # цвет пустой клетки
        self.text_color = BLACK # цвет текста

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """
        Отрисовывает клетку и букву внутри неё
        """
        pygame.draw.rect(screen, self.color, self.rect, border_radius=5) # Рисуем фон клетки (border_r делает углы круглыми)

        if self.letter: # eсли в клетке есть буква, рисуем её
            text_surface = font.render(self.letter, True, self.text_color) # добавл картинку с текстом
            text_rect = text_surface.get_rect(center=self.rect.center) # центрируем текст внутри клетки
            screen.blit(text_surface, text_rect) # накладываем текст на экран

class Grid:
    """
    Класс игровой сетки (5x6)
    Управляет клетками, вводом букв и обновлением цветов
    """

    def __init__(self):
        self.cells = [] # двумерный массив (список списков) с клетками
        self.current_row = 0 # текущая строка, в которую вводит игрок
        self.current_col = 0 # текущая колонка (позиция курсора)

        for row in range(GRID_ROWS): # сетка
            row_cells = []
            for col in range(GRID_COLS): # коорды для каждой клетки
                x = GRID_START_X + col * (CELL_SIZE + CELL_MARGIN)
                y = GRID_START_Y + row * (CELL_SIZE + CELL_MARGIN)
                row_cells.append(Cell(x, y, CELL_SIZE))
            self.cells.append(row_cells)

    def add_letter(self, letter: str):
        """Закидываю букву в текущую позицию"""
        if self.current_col < GRID_COLS:
            self.cells[self.current_row][self.current_col].letter = letter
            self.current_col += 1

    def remove_letter(self):
        """Удаляет последнюю введенную букву Backspace"""
        if self.current_col > 0:
            self.current_col -= 1
            self.cells[self.current_row][self.current_col].letter = ""

    def get_current_guess(self) -> str:
        """Возвращает слово, которое сейчас набрано в текущей строке"""
        # Собираем все буквы из текущей строки в одну строку
        return "".join([cell.letter for cell in self.cells[self.current_row]])

    def update_colors(self, result_list: list[str]):
        """
        Обновляет цвета клеток после проверки слова и сдвигаем курсор на новую строчку
        """

        for col in range(GRID_COLS):
            status = result_list[col]
            cell = self.cells[self.current_row][col]

            if status == 'correct': # в зависимости от статуса красим клетку
                cell.color = GREEN
                cell.text_color = WHITE
            elif status == 'wrong_spot':
                cell.color = YELLOW
                cell.text_color = WHITE
            else:
                cell.color = GREY
                cell.text_color = WHITE

        self.current_row += 1 # переход на next str
        self.current_col = 0

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Отрисовывает всю сетку"""
        for row in self.cells:
            for cell in row:
                cell.draw(screen, font)

class TextInput:
    """
    Поле для ввода секретного слова в начале игры
    """

    def __init__(self, x: int, y: int, w: int, h: int):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = ""
        self.active = True

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """
        Обрабатывает нажатия клавиш, когда игрок вводит секретное слово
        Возвр слово, если нажат Enter, иначе None
        """

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1] # delete последний символ
            elif event.key == pygame.K_RETURN:
                return self.text # возвр введенное слово
            else:
                if len(self.text) < 5 and event.unicode.isalpha(): # add символ, если это буква и длина меньше 5
                    self.text += event.unicode.upper()
        return None

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """Отрисовывает рамку поля ввода и сам текст"""
        pygame.draw.rect(screen, BLACK, self.rect, 2, border_radius=5)
        text_surface = font.render(self.text, True, BLACK)
        screen.blit(text_surface, (self.rect.x + 15, self.rect.y + 10))