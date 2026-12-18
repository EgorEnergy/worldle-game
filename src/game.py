"""
Главный модуль игры
Поддерживает:
1. Запуск с параметрами из CLI (длина слова 4/5/6, количество попыток)
2. Премиальный тёмный интерфейс с шапкой, вкладками и карточками
3. Кастомную аватарку игрока (assets/avatar.png или .jpg) в окне и в профиле
4. Вкладку «Профиль» со статистикой из saves/save.json
5. Вкладку «Другие игры» с прогресс-барами проектов в разработке
Игровой цикл соответствует Pygame.pdf: while running, clock.tick(FPS), flip()
"""

# «Мозг» и главный цикл: состояния (SETUP/PLAY/END), вкладки (GAME/PROFILE/OTHER), загрузка аватарки,
# сохранения, статистика, отрисовка экранов.

import pygame
import sys
import logging
import json
import os

from src.settings import *
from src.logic import GameLogic
from src.ui_elements import Grid, TextInput, StyledButton
from src.keyboard import Keyboard

os.makedirs("logs", exist_ok=True) # Настройка логирования в logs/game.log
logging.basicConfig(
    filename="logs/game.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class Game:
    """Главный класс, управляющий игрой, вкладками и настройками"""

    def __init__(self, word_length: int = DEFAULT_WORD_LENGTH, rows: int = GRID_ROWS):
        """
        Инициализация игры.
        Аргументы имеют значения по умолчанию, чтобы старые тесты Game() работали
        """
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Worldle Game by VKB-33")
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.SysFont("Segoe UI", 26, bold=True) # Шрифты
        self.font_large = pygame.font.SysFont("Segoe UI", 32, bold=True)
        self.font_medium = pygame.font.SysFont("Segoe UI", 22, bold=True)
        self.font_small = pygame.font.SysFont("Segoe UI", 16)
        self.font_tiny = pygame.font.SysFont("Segoe UI", 13)

        self.state = "SETUP" # Фаза игры (совместимость с тестами): SETUP -> PLAY -> END
        self.tab = "GAME" # Активная вкладка интерфейса: GAME, PROFILE, OTHER

        # Параметры из CLI (если передана некорр длина , то берём дефолт)
        self.word_length = word_length if word_length in WORD_LENGTHS else DEFAULT_WORD_LENGTH
        self.grid_rows = rows if rows > 0 else GRID_ROWS

        self.secret_word = ""
        self.message = ""

        self.avatar_original = self.load_avatar_image() # Загружаем аватарку
        self.avatar_circle = None
        if self.avatar_original is not None:
            pygame.display.set_icon(self.avatar_original) # Делаем иконку окна из аватарки
            self.avatar_circle = self.make_circle_avatar(self.avatar_original, 64) # версию 64x64 для экрана профиля

        self.text_input = TextInput(160, 330, 200, 54, max_len=self.word_length) # Интерфейсные элементы игры
        self.grid = Grid(cols=self.word_length, rows=self.grid_rows)
        self.keyboard = Keyboard()

        self.length_buttons = [] # Кнопки выбора длины слова (4, 5, 6) на экране SETUP
        self.build_length_buttons()

        self.tab_buttons = [ # Кнопки верхней панели вкладок
            StyledButton("Играть", 20, 14, 145, 42, NAV_BG, BLACK),
            StyledButton("Мой профиль", 175, 14, 155, 42, NAV_BG, BLACK),
            StyledButton("Другие игры", 340, 14, 160, 42, NAV_BG, BLACK),
        ]

        self.reset_stats_btn = StyledButton( # Кнопка сброса статы в профиле
            "Сброс статистики", 160, 680, 200, 46, (90, 35, 45), WHITE
        )

        self.stats = self.load_stats() # Загружаем статистику из saves/save.json

    def get_asset_path(self, filename: str) -> str: # работаем с аватаркой
        """
        Возвращает путь к файлу из папки assets.
        Учитывает работу как из PyCharm, так и из собранного .exe (PyInstaller)
        """
        if hasattr(sys, "_MEIPASS"): # Если программа запущена как .exe, PyInstaller распаковывает файлы в sys._MEIPASS
            return os.path.join(sys._MEIPASS, "assets", filename)
        return os.path.join("assets", filename)

    def load_avatar_image(self) -> pygame.Surface | None:
        """
        Ищет assets/avatar.png (или .jpg/.jpeg) и загружает картинку
        Если файла нет - возвращает None (игра нарисует заглушку с буквой W)
        """
        for ext in ("png", "jpg", "jpeg"):
            path = self.get_asset_path(f"avatar.{ext}")
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    logging.info(f"Аватарка загружена: {path}")
                    return img
                except Exception as e:
                    logging.warning(f"Ошибка загрузки аватарки {path}: {e}")
        return None

    def make_circle_avatar(self, image: pygame.Surface, size: int = 64) -> pygame.Surface:
        """
        Обрезает квадратную/прямоугольную аватарку в круг размера size x size.
        Использует альфа-канал и режим BLEND_RGBA_MULT.
        """
        scaled = pygame.transform.smoothscale(image, (size, size)) # делаем исходную картинку до квадрата size x size
        avatar_surf = pygame.Surface((size, size), pygame.SRCALPHA) # Создаём прозрачную поверхность и кладём туда фото
        avatar_surf.blit(scaled, (0, 0))
        mask = pygame.Surface((size, size), pygame.SRCALPHA) # Рисуем круглую белую маску
        pygame.draw.circle(mask, (255, 255, 255, 255), (size // 2, size // 2), size // 2)

        avatar_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT) # * альфу картинки на маску = углы прозрачные
        return avatar_surf

    def load_stats(self) -> dict: # работаем со статистикой и сохраняем
        """Читает saves/save.json и возвращает словарь статистики."""
        defaults = {
            "games_played": 0,
            "wins": 0,
            "losses": 0,
            "current_streak": 0,
            "best_streak": 0,
            "last_result": "Нет игр",
        }
        try:
            if os.path.exists("saves/save.json"):
                with open("saves/save.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                loaded = data.get("stats", {})
                for k, v in defaults.items():
                    defaults[k] = loaded.get(k, v)
        except Exception as e:
            logging.warning(f"Не удалось загрузить статистику: {e}")
        return defaults

    def save_game(self) -> None:
        """Сохраняет текущее состояние игры и статистику в saves/save.json."""
        os.makedirs("saves", exist_ok=True)
        data = {
            "secret_word": self.secret_word,
            "state": self.state,
            "message": self.message,
            "current_row": self.grid.current_row,
            "word_length": self.word_length,
            "rows": self.grid_rows,
            "stats": self.stats,
        }
        with open("saves/save.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        logging.info("Игра сохранена в saves/save.json")

    def update_stats(self, won: bool) -> None:
        """Обновляет статистику после завершения партии."""
        self.stats["games_played"] += 1
        if won:
            self.stats["wins"] += 1
            self.stats["current_streak"] += 1
            if self.stats["current_streak"] > self.stats["best_streak"]:
                self.stats["best_streak"] = self.stats["current_streak"]
            self.stats["last_result"] = "Победа"
        else:
            self.stats["losses"] += 1
            self.stats["current_streak"] = 0
            self.stats["last_result"] = "Поражение"
        self.save_game()

    def build_length_buttons(self): # вспомогательные методы для интерфейса
        """Создаёт кнопки выбора длины слова (4, 5, 6)."""
        self.length_buttons = []
        btn_w, btn_h, gap = 70, 46, 18
        total_w = len(WORD_LENGTHS) * btn_w + (len(WORD_LENGTHS) - 1) * gap
        start_x = (WIDTH - total_w) // 2
        for idx, length in enumerate(WORD_LENGTHS):
            x = start_x + idx * (btn_w + gap)
            self.length_buttons.append(
                StyledButton(str(length), x, 270, btn_w, btn_h, DARK_GREY, WHITE)
            )

    def select_word_length(self, length: int):
        """Меняет выбранную длину слова и синхронизирует поле ввода/сетку."""
        self.word_length = length
        self.text_input.max_len = length
        self.text_input.text = self.text_input.text[:length]
        self.grid = Grid(cols=self.word_length, rows=self.grid_rows)
        self.message = ""

    def draw_background(self):
        """Рисует премиальный фон с градиентной полосой и декоративными окружностями."""
        self.screen.fill(BG_COLOR)
        pygame.draw.rect(self.screen, BG_GRADIENT_TOP, (0, 0, WIDTH, 260))
        pygame.draw.circle(self.screen, (30, 40, 70), (WIDTH - 40, 180), 120, 1)
        pygame.draw.circle(self.screen, (35, 48, 82), (40, 520), 150, 1)

    def draw_card(self, rect: pygame.Rect, title: str | None = None):
        """Рисует карточку с тенью, фоном, рамкой и опциональным заголовком."""
        shadow = rect.move(0, 6)
        pygame.draw.rect(self.screen, (8, 11, 20), shadow, border_radius=16)
        pygame.draw.rect(self.screen, CARD_BG, rect, border_radius=16)
        pygame.draw.rect(self.screen, CARD_BORDER, rect, 1, border_radius=16)
        if title:
            t_surf = self.font_medium.render(title, True, WHITE)
            self.screen.blit(t_surf, (rect.x + 22, rect.y + 18))
            pygame.draw.line(
                self.screen, ACCENT,
                (rect.x + 22, rect.y + 52),
                (rect.x + 120, rect.y + 52), 3
            )

    def draw_header(self):
        """Рисует верхнюю панель с вкладками."""
        pygame.draw.rect(self.screen, NAV_BG, (0, 0, WIDTH, 70))
        pygame.draw.line(self.screen, CARD_BORDER, (0, 70), (WIDTH, 70), 1)
        tabs = ["GAME", "PROFILE", "OTHER"]
        for i, btn in enumerate(self.tab_buttons):
            active = (self.tab == tabs[i])
            btn.draw(self.screen, self.font_small, active=active)

    def run(self): # игровой цикл
        """Главный игровой цикл как в Pygame.pdf"""
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self.handle_event(event)

            self.draw_background()
            self.draw_header()
            self.draw(dt)
            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def handle_event(self, event: pygame.event.Event):
        """Обрабатывает события мыши и клавиатуры для всех вкладок."""
        if event.type == pygame.MOUSEBUTTONDOWN: # Клик по вкладкам верхней панели
            tabs = ["GAME", "PROFILE", "OTHER"]
            for i, btn in enumerate(self.tab_buttons):
                if btn.is_clicked(event.pos):
                    self.tab = tabs[i]
                    return

        if self.tab == "GAME": # !!! тут загадывается слово тут реализованна игровая логика
            if self.state == "SETUP":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for idx, btn in enumerate(self.length_buttons):
                        if btn.is_clicked(event.pos):
                            self.select_word_length(WORD_LENGTHS[idx])
                            return

                word = self.text_input.handle_event(event)
                if word is not None:
                    if len(word) == self.word_length:
                        self.secret_word = word
                        self.grid = Grid(cols=self.word_length, rows=self.grid_rows)
                        self.state = "PLAY"
                        self.message = ""
                        logging.info(f"Загадано слово длины {self.word_length}")
                    else:
                        self.message = f"Слово должно быть из {self.word_length} букв!"

            elif self.state == "PLAY": # тут происходит запись слов и тут реализованна игровая логика
                if event.type == pygame.KEYDOWN: # с физич клавы
                    if event.key == pygame.K_BACKSPACE:
                        self.grid.remove_letter()
                    elif event.key == pygame.K_RETURN:
                        self.submit_guess()
                    elif event.unicode.isalpha() and len(event.unicode) > 0:
                        self.grid.add_letter(event.unicode.upper())

                if event.type == pygame.MOUSEBUTTONDOWN: # с экранной клавы
                    key = self.keyboard.handle_click(event.pos)
                    if key == "BACKSPACE":
                        self.grid.remove_letter()
                    elif key == "ENTER":
                        self.submit_guess()
                    elif key:
                        self.grid.add_letter(key)

            elif self.state == "END":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.reset_game()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if pygame.Rect(140, 760, 240, 42).collidepoint(event.pos):
                        self.reset_game()

        elif self.tab == "PROFILE":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.reset_stats_btn.is_clicked(event.pos):
                    self.stats = {
                        "games_played": 0, "wins": 0, "losses": 0,
                        "current_streak": 0, "best_streak": 0,
                        "last_result": "Нет игр"
                    }
                    self.save_game()
                    self.message = "Статистика сброшена"

        elif self.tab == "OTHER":
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.tab = "GAME"

    def submit_guess(self):
        """Проверяет введённое слово (совместимо с существующими тестами)."""
        guess = self.grid.get_current_guess()

        if len(guess) != self.grid.cols:
            self.message = "Недостаточно букв!"
            return

        self.message = ""
        result = GameLogic.check_word(self.secret_word, guess) # это чистая логика в src/logic
        self.grid.update_colors(result)
        self.keyboard.update_key_colors(guess, result)

        if guess == self.secret_word:
            self.state = "END"
            self.message = "ПОБЕДА! Вы угадали слово!"
            self.update_stats(won=True)
        elif self.grid.current_row >= self.grid.rows:
            self.state = "END"
            self.message = f"ПРОИГРЫШ! Слово было: {self.secret_word}"
            self.update_stats(won=False)

        logging.info(f"Попытка: {guess}, результат: {result}, состояние: {self.state}")

    def reset_game(self) -> None:
        """Сбрасывает партию в SETUP, сохраняя выбранную длину слова и rows."""
        self.state = "SETUP"
        self.text_input = TextInput(160, 330, 200, 54, max_len=self.word_length)
        self.grid = Grid(cols=self.word_length, rows=self.grid_rows)
        self.keyboard = Keyboard()
        self.message = ""
        self.secret_word = ""
        self.save_game()

    def draw(self, dt: float): # рисуем экраны
        """Роутинг отрисовки по активной вкладке."""
        if self.tab == "GAME":
            self.draw_game_screen(dt)
        elif self.tab == "PROFILE":
            self.draw_profile_screen()
        elif self.tab == "OTHER":
            self.draw_other_games_screen()

    def draw_game_screen(self, dt: float):
        """Отрисовка экрана игры (SETUP / PLAY / END)."""
        if self.state == "SETUP":
            card = pygame.Rect(35, 120, WIDTH - 70, 560)
            self.draw_card(card, "Создание игры")

            title = self.font_large.render("Загадайте слово", True, WHITE)
            self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 190))

            sub = self.font_small.render(
                "Выберите длину слова и введите его с клавиатуры",
                True, TEXT_MUTED
            )
            self.screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 235))

            for idx, btn in enumerate(self.length_buttons):
                active = (WORD_LENGTHS[idx] == self.word_length)
                btn.draw(self.screen, self.font_medium, active=active)

            self.text_input.draw(self.screen, self.font_large)

            hint = self.font_tiny.render(
                f"Нажмите Enter для старта (нужно {self.word_length} букв)",
                True, TEXT_MUTED
            )
            self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 405))

            if self.message:
                err = self.font_small.render(self.message, True, GOLD)
                self.screen.blit(err, (WIDTH // 2 - err.get_width() // 2, 450))

            badge = pygame.Rect(80, 560, WIDTH - 160, 70)
            pygame.draw.rect(self.screen, NAV_BG, badge, border_radius=12)
            pygame.draw.rect(self.screen, CARD_BORDER, badge, 1, border_radius=12)
            b_text = self.font_tiny.render(
                "VKB-33 • Поддержка длины 4 / 5 / 6",
                True, GOLD
            )
            self.screen.blit(b_text, (WIDTH // 2 - b_text.get_width() // 2, 588))

        else:
            info = self.font_small.render(
                f"Длина слова: {self.word_length}   |   Попытка: {min(self.grid.current_row + 1, self.grid.rows)}/{self.grid.rows}",
                True, TEXT_MUTED
            )
            self.screen.blit(info, (WIDTH // 2 - info.get_width() // 2, 88))

            self.grid.draw(self.screen, self.font_large)
            self.keyboard.draw(self.screen, self.font_small)

            if self.message:
                color = RED if "Недостаточно" in self.message else (
                    GREEN if "ПОБЕДА" in self.message else GOLD
                )
                msg_surface = self.font_medium.render(self.message, True, color)
                self.screen.blit(
                    msg_surface,
                    (WIDTH // 2 - msg_surface.get_width() // 2, 465)
                )

            if self.state == "END":
                restart_rect = pygame.Rect(140, 760, 240, 42)
                pygame.draw.rect(self.screen, ACCENT, restart_rect, border_radius=10)
                r_text = self.font_small.render("Играть ещё (Пробел)", True, WHITE)
                self.screen.blit(
                    r_text,
                    (WIDTH // 2 - r_text.get_width() // 2, 772)
                )

    def draw_profile_screen(self):
        """Отрисовка вкладки «Личный кабинет» со статистикой и аватаркой."""
        card = pygame.Rect(35, 100, WIDTH - 70, 560)
        self.draw_card(card, "Личный кабинет")

        if self.avatar_circle is not None: # Отрисовка аватарки: либо круглая картинка / заглушка с буквой W
            pygame.draw.circle(self.screen, ACCENT, (95, 200), 36) # светлое кольцо вокруг аватарки
            pygame.draw.circle(self.screen, WHITE, (95, 200), 34)
            self.screen.blit(self.avatar_circle, (95 - 32, 200 - 32))
        else:
            pygame.draw.circle(self.screen, ACCENT, (95, 200), 34)
            avatar_text = self.font_medium.render("W", True, WHITE)
            self.screen.blit(avatar_text, (82, 182))

        name = self.font_medium.render("Игрок Worldle", True, WHITE)
        self.screen.blit(name, (145, 178))
        role = self.font_tiny.render("Аккаунт - Статистика", True, TEXT_MUTED)
        self.screen.blit(role, (145, 205))

        played = self.stats.get("games_played", 0)
        wins = self.stats.get("wins", 0)
        losses = self.stats.get("losses", 0)
        winrate = int((wins / played) * 100) if played > 0 else 0

        stats_data = [
            ("Сыграно игр", str(played)),
            ("Побед", str(wins)),
            ("Поражений", str(losses)),
            ("Винрейт", f"{winrate}%"),
            ("Текущая серия", str(self.stats.get("current_streak", 0))),
            ("Лучшая серия", str(self.stats.get("best_streak", 0))),
        ]

        start_x, start_y = 60, 265
        box_w, box_h = 185, 95
        gap_x, gap_y = 30, 20

        for idx, (label, value) in enumerate(stats_data):
            col = idx % 2
            row = idx // 2
            bx = start_x + col * (box_w + gap_x)
            by = start_y + row * (box_h + gap_y)
            box = pygame.Rect(bx, by, box_w, box_h)
            pygame.draw.rect(self.screen, NAV_BG, box, border_radius=12)
            pygame.draw.rect(self.screen, CARD_BORDER, box, 1, border_radius=12)

            val_surf = self.font_large.render(value, True, GOLD if idx in (1, 5) else WHITE)
            self.screen.blit(val_surf, (bx + 18, by + 14))
            lbl_surf = self.font_tiny.render(label, True, TEXT_MUTED)
            self.screen.blit(lbl_surf, (bx + 18, by + 62))

        last = self.font_small.render(
            f"Последняя игра: {self.stats.get('last_result', 'Нет игр')}",
            True, WHITE
        )
        self.screen.blit(last, (70, 615))

        self.reset_stats_btn.draw(self.screen, self.font_small, active=False)

    def draw_other_games_screen(self):
        """Отрисовка вкладки «Другие игры» (анонсы проектов в разработке)."""
        title = self.font_large.render("Лаборатория игр", True, WHITE)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 105))
        sub = self.font_small.render("Новые проекты в разработке", True, TEXT_MUTED)
        self.screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 145))

        games = [
            ("Кроссворд 2.0", "Слова и пересечения", 65),
            ("Виселица: Neon", "Классика в неоне", 40),
            ("Анаграммы PRO", "Собери слово за минуту", 25),
        ]

        start_y = 200
        card_h = 150
        gap = 22

        for idx, (g_name, g_desc, progress) in enumerate(games):
            y = start_y + idx * (card_h + gap)
            card = pygame.Rect(40, y, WIDTH - 80, card_h)
            self.draw_card(card)

            n_surf = self.font_medium.render(g_name, True, WHITE)
            self.screen.blit(n_surf, (60, y + 20))
            d_surf = self.font_tiny.render(g_desc, True, TEXT_MUTED)
            self.screen.blit(d_surf, (60, y + 52))

            badge_rect = pygame.Rect(WIDTH - 175, y + 20, 120, 28)
            pygame.draw.rect(self.screen, (70, 50, 20), badge_rect, border_radius=8)
            b_surf = self.font_tiny.render("В разработке", True, GOLD)
            self.screen.blit(
                b_surf,
                (badge_rect.centerx - b_surf.get_width() // 2,
                 badge_rect.centery - b_surf.get_height() // 2)
            )

            bar_bg = pygame.Rect(60, y + 95, WIDTH - 120, 14)
            pygame.draw.rect(self.screen, NAV_BG, bar_bg, border_radius=7)
            fill_w = int(bar_bg.width * (progress / 100))
            bar_fill = pygame.Rect(60, y + 95, fill_w, 14)
            pygame.draw.rect(self.screen, ACCENT, bar_fill, border_radius=7)

            p_surf = self.font_tiny.render(f"Готовность: {progress}%", True, TEXT_MUTED)
            self.screen.blit(p_surf, (60, y + 118))

        footer = self.font_tiny.render(
            "Нажмите в любом месте, чтобы вернуться в игру",
            True, TEXT_MUTED
        )
        self.screen.blit(footer, (WIDTH // 2 - footer.get_width() // 2, 760))