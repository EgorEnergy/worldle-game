<p align="center">
  <img src="assets/avatar.png" alt="Worldle Game Logo" width="140" />
</p>

<h1 align="center">Worldle Game — Premium Edition</h1>

<p align="center">
  <b>Авторы:</b> Mashtaler Yegor (<a href="https://github.com/EgorEnergy">EgorEnergy</a>) & Nastya A.A (<a href="https://github.com/nastya20060708-crypto">nastya20060708-crypto</a>)<br>
  <b>Группа:</b> ВКБ-33
</p>

---

## О проекте

**Worldle Game** — десктопная игра в стиле Wordle, разработанная на Python с использованием `pygame-ce` и объектно-ориентированного подхода. Проект включает премиальный тёмный интерфейс, выбор длины слова, экранную клавиатуру, личный кабинет со статистикой, систему логирования и сохранений, юнит-тесты и HTML-документацию.

---

## Скриншот

<p align="center">
  <img src="[https://videovssylku.ru/i/screenshot.3Vw9k](https://fotovssylku.ru/i/screenshot.8pNCy)" alt="Скриншот игры Worldle Game" width="460" />
</p>

<p align="center">
  <img src="https://fotovssylku.ru/i/profile.8pNxh" alt="Скриншот личного кабинета Worldle Game" width="460" />
</p>

---

## Возможности

### Игровой процесс
- Поддержка слов длиной **4, 5 и 6 букв** (выбор в интерфейсе и через CLI).
- Корректная обработка повторяющихся букв (дубликатов).
- Цветовая индикация: зелёный — буква на своём месте, жёлтый — есть в слове, но не на этом месте, серый — буквы нет.
- Ввод как с физической клавиатуры, так и с экранной (мышью).
- До 6 попыток (количество строк настраивается через CLI).

### Интерфейс и разделы
- Премиальная тёмная тема с карточками, тенями и акцентами.
- Верхняя панель навигации с вкладками:
  - **Игра** — основной процесс угадывания.
  - **Профиль** — статистика игрока (сыграно, победы, поражения, винрейт, серии), круглая аватарка, сброс статистики.
  - **Другие игры** — раздел с анонсами будущих проектов и прогресс-барами.

### Архитектура и ООП
- Базовый класс `UIElement` (абстракция общего прямоугольника `pygame.Rect`).
- Наследование и вызов `super()`: `Cell`, `TextInput`, `StyledButton`, `Button`.
- Инкапсуляция: `Grid` управляет клетками только через методы.
- Полиморфизм: собственный `draw()` у каждого UI-элемента.
- Магические методы: `__init__`, `__str__`, `__len__`.
- Разделение ответственности: чистая логика (`logic.py`) не зависит от Pygame.

### Данные, логи и документация
- Логирование всех попыток и сохранений в `logs/game.log`.
- Сохранение состояния партии и статистики в `saves/save.json`.
- Docstrings во всех модулях, классах и методах.
- Сгенерированная HTML-документация (`pydoc`) в папке `documents/`.

### Тестирование и сборка
- 12 юнит-тестов (`unittest`) покрывают логику, интерфейс, клавиатуру и главный класс игры.
- Поддержка работы тестов в headless-режиме (`SDL_VIDEODRIVER=dummy`).
- Сборка в один исполняемый файл `.exe` через `PyInstaller` с кастомной иконкой и аватаркой.

---

### Команды запуска

- python main.py

- python -m unittest discover tests -v   

- python main.py --length 4

- python main.py --length 6 --rows 8

- python main.py --help

- python -m unittest tests.test_logic -v

- python -m unittest tests.test_game -v

- python -m unittest tests.test_ui_elements -v

- python -m unittest tests.test_keyboard -v

## Структура проекта

```text
worldle-game/
├── assets/                 # Аватарка, иконка .ico, скриншоты
├── documents/              # HTML-документация pydoc
├── logs/                   # Лог-файл game.log
├── saves/                  # Файл сохранения save.json
├── src/                    # Исходный код
│   ├── __init__.py
│   ├── settings.py         # Константы, цвета, размеры
│   ├── logic.py            # Чистая логика проверки слов (GameLogic)
│   ├── ui_elements.py      # UIElement, Cell, Grid, TextInput, StyledButton
│   ├── keyboard.py         # Button, Keyboard
│   └── game.py             # Главный класс Game (игровой цикл и состояния)
├── tests/                  # Юнит-тесты (unittest)
│   ├── __init__.py
│   ├── test_logic.py
│   ├── test_game.py
│   ├── test_ui_elements.py
│   └── test_keyboard.py
├── main.py                 # Точка входа + argparse
├── requirements.txt        # Зависимости (pygame-ce)
├── .gitignore
└── README.md