"""
Главный файл запуска игры Worldle Game
Поддерживает передачу параметров из командной строки через argparse:
    python main.py --length 4
    python main.py --length 6 --rows 8
    python main.py --help
"""
import argparse
import ctypes
from src.game import Game
from src.settings import WORD_LENGTHS, DEFAULT_WORD_LENGTH, GRID_ROWS

# Устанавливаем AppUserModelID для Windows, чтобы на панели задач
# отображалась иконка игры, а не стандартная иконка Python.
try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("worldle.game.premium.v1")
except Exception:
    pass


def parse_arguments() -> argparse.Namespace:
    """
    Создаёт парсер аргументов командной строки (argparse)
    и возвращает разобранные аргументы
    """
    parser = argparse.ArgumentParser(
        description="Worldle Game - игра в стиле Wordle"
    )

    parser.add_argument( # аргумент длины слова --length, допускаются только 4, 5 или 6
        "-l", "--length",
        type=int,
        choices=WORD_LENGTHS, # допустимые значения 4, 5, 6
        default=DEFAULT_WORD_LENGTH, # по умолчанию 5 букв
        help="Длина загадываемого слова 4, 5 или 6 (по умолчанию 5)"
    )

    parser.add_argument( # аргумент кол-ва попыток строк сетки --rows
        "-r", "--rows",
        type=int,
        default=GRID_ROWS, # по умолчанию 6 попыток
        help="Количество попыток (строк сетки, по умолчанию 6)"
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments() # разбираем аргументы командной строки
    game = Game(word_length=args.length, rows=args.rows) # Создаём игру с переданными пар-ми и запус главного цикла
    game.run()