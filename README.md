# Worldle Game — Premium Edition
**Авторы:** Mashtaler Yegor (`EgorEnergy`) & Nastya A.A (`nastya20060708-crypto`), VKB-33

Игра в стиле Wordle на Python с использованием `pygame-ce` и `unittest`.

## Возможности
- Выбор длины слова на старте: **4 / 5 / 6 букв**
- Премиальный тёмный интерфейс с карточками и вкладками
- Вкладка **«Профиль»** — статистика игрока (сыграно, победы, поражения, винрейт, серии)
- Вкладка **«Другие игры»** — анонсы будущих проектов в разработке
- Экранная и физическая клавиатура
- Логирование в `logs/game.log`
- Сохранение состояния и статистики в `saves/save.json`
- HTML-документация (`pydoc`) в папке `documents/`
- Юнит-тесты (`unittest`) в папке `tests/`
- Добавленна новая аватарка и аргументы командной строчки

## Структура проекта
- `src/` — исходный код (settings, logic, ui_elements, keyboard, game)
- `tests/` — тесты для всех ключевых классов
- `documents/` — сгенерированная HTML-документация
- `logs/` — лог-файл игры
- `saves/` — JSON с состоянием и статистикой

## Запуск
```bash
python main.py
python -m unittest discover tests  

python main.py --length 4
python main.py --length 6 --rows 8
python main.py --help

python -m unittest discover tests -v

python -m unittest tests.test_logic -v
python -m unittest tests.test_game -v
python -m unittest tests.test_ui_elements -v
python -m unittest tests.test_keyboard -v