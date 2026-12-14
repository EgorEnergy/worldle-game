"""
Главный файл запуска игры
"""
from src.game import Game

if __name__ == "__main__":
    # Создаем объект игры и запускаем бесконечный цикл
    game = Game()
    game.run()