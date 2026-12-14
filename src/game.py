"""
Главный модуль игры, связывающий логику и интерфейс.
Реализует игровой цикл (Game Loop)
"""
import pygame
import sys
import logging
import json
import os
from src.settings import *
from src.logic import GameLogic
from src.ui_elements import Grid, TextInput
from src.keyboard import Keyboard


# Настройка логирования в файл logs/game.log
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/game.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class Game:
    """
    Главный класс, управляющий игрой
    """

    def __init__(self):
        pygame.init() # Инициализация Pygame
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Worldle Game - Угадай слово")

        self.clock = pygame.time.Clock() # Часы для контроля FPS

        self.font_large = pygame.font.SysFont('Arial', 36, bold=True) # Шрифты
        self.font_medium = pygame.font.SysFont('Arial', 28)
        self.font_small = pygame.font.SysFont('Arial', 20)

        self.state = "SETUP" # Состояния игры: SETUP (ввод слова), PLAY (игра), END (конец)
        self.secret_word = ""
        self.message = ""

        self.text_input = TextInput(150, 350, 200, 60) # Объекты интерфейса
        self.grid = Grid()
        self.keyboard = Keyboard()


    def run(self):
        """
        Главный игровой цикл
        Работает, пока running == True
        """
        running = True

        # Бесконечный цикл
        while running:
            # dt (delta time) - время между кадрами в секундах
            # Нужно для плавной анимации
            dt = self.clock.tick(FPS) / 1000

            for event in pygame.event.get(): # обработка событий
                if event.type == pygame.QUIT:
                    running = False

                if self.state == "SETUP": # Логика для экрана ввода слова
                    word = self.text_input.handle_event(event)
                    if word:
                        if len(word) == 5:
                            self.secret_word = word
                            self.state = "PLAY"
                        else:
                            self.message = "Слово должно быть из 5 букв!"

                elif self.state == "PLAY": # Логика для игрового процесса
                    if event.type == pygame.KEYDOWN: # Ввод с физ клавы
                        if event.key == pygame.K_BACKSPACE:
                            self.grid.remove_letter()
                        elif event.key == pygame.K_RETURN:
                            self.submit_guess()
                        elif event.unicode.isalpha() and len(event.unicode) > 0:
                            self.grid.add_letter(event.unicode.upper())

                    if event.type == pygame.MOUSEBUTTONDOWN: # Ввод с экранной клавиатуры (мышкой)
                        key = self.keyboard.handle_click(event.pos)
                        if key == "BACKSPACE":
                            self.grid.remove_letter()
                        elif key == "ENTER":
                            self.submit_guess()
                        elif key:
                            self.grid.add_letter(key)

                elif self.state == "END": # Логика для экрана окончания игры
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                        self.reset_game()

            self.screen.fill(BG_COLOR) # отрисовка
            self.draw(dt)
            pygame.display.flip()  # Показываем нарисованное (переход на новый кадр)

        pygame.quit() # Корректное закрытие
        sys.exit()

    def submit_guess(self):
        """Обрабатывает попытку угадать слово"""
        guess = self.grid.get_current_guess()

        if len(guess) != GRID_COLS:
            self.message = "Недостаточно букв!"
            return

        self.message = "" # Очищаем сообщение об ошибке

        # Получаем результат проверки через класс логики
        result = GameLogic.check_word(self.secret_word, guess)

        # Обновляем цвета на сетке и клавиатуре
        self.grid.update_colors(result)
        self.keyboard.update_key_colors(guess, result)

        # Проверка на победу
        if guess == self.secret_word:
            self.state = "END"
            self.message = "ПОБЕДА! Вы угадали слово!"

        # Проверка на поражение (закончились попытки)
        elif self.grid.current_row >= GRID_ROWS:
            self.state = "END"
            self.message = f"ПРОИГРЫШ! Слово было: {self.secret_word}"

        logging.info(f"Попытка: {guess}, результат: {result}, состояние: {self.state}")

    def draw(self, dt: float):
        """Отрисовывает всё в зависимости от состояния игры"""

        if self.state == "SETUP":
            title = self.font_large.render("Загадайте слово", True, BLACK) # Заголовок
            self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))

            subtitle = self.font_small.render("(из 5 букв, нажмите Enter)", True, GREY)
            self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 280))

            self.text_input.draw(self.screen, self.font_large) # Поле ввода

            if self.message: # Сообщение об ошибке
                err = self.font_small.render(self.message, True, RED)
                self.screen.blit(err, (WIDTH // 2 - err.get_width() // 2, 430))

        elif self.state == "PLAY" or self.state == "END":
            self.grid.draw(self.screen, self.font_large) # Отрисовка игрового поля

            self.keyboard.draw(self.screen, self.font_small) # Отрисовка клавиатуры

            # Отрисовка сообщений (ошибки ввода или конца игры)
            if self.message:
                color = RED if "Недостаточно" in self.message else BLACK
                msg_surface = self.font_medium.render(self.message, True, color)
                self.screen.blit(msg_surface, (WIDTH // 2 - msg_surface.get_width() // 2, 480))

            # Если игра окончена, показываем подсказку для рестарта
            if self.state == "END":
                restart_text = self.font_small.render("Нажмите ПРОБЕЛ для рестарта", True, BLACK)
                self.screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, 520))

    def save_game(self) -> None:
        """Сохраняет текущее состояние игры в saves/save.json."""
        os.makedirs("saves", exist_ok=True)
        data = {
            "secret_word": self.secret_word,
            "state": self.state,
            "message": self.message,
            "current_row": self.grid.current_row,
        }
        with open("saves/save.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        logging.info("Игра сохранена в saves/save.json")

    def reset_game(self) -> None:
        """
        Сбрасывает игру в начальное состояние.
        """
        self.state = "SETUP"
        self.text_input = TextInput(150, 350, 200, 60)
        self.grid = Grid()
        self.keyboard = Keyboard()
        self.message = ""
        self.secret_word = ""
        self.save_game()