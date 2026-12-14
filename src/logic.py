"""
Модуль чистой логики игры. Здесь происходит сравнение загаданного слова с введенным
"""

class GameLogic:
    """
    Класс, содерж static методы для проверок слов, озн что не нужно создавать объект класса, чтобы им воспользоваться
    """

    @staticmethod
    def check_word(secret_word: str, guess_word: str) -> list[str]:
        """
        Сравнивает загаданное слово с введенным

        Аргументы:
            secret_word(str): Слово, которое загадали
            guess_word (str): Слово, которое пытаемся угадать

        Возвращает:
            list[str]: Список из 5 строк-статусов для каждой буквы:
                       'correct' - буква на своем месте (зеленая)
                       'wrong_spot' - буква есть, но не там (желтая)
                       'wrong' - буквы нет в слове (серая)
        """

        secret_word = secret_word.upper()
        guess_word = guess_word.upper()
        result = ['wrong'] * 5 # сначала все буквы считаем неправ

        # Массив для слежки использ букв в секр слове, надо для прав обработки дубликов (в слове СЛОВО две О)
        secret_used = [False] * 5

        for i in range(5): # Ищем точные совпадения (зеленый цвет)
            if guess_word[i] == secret_word[i]:
                result[i] = 'correct'
                secret_used[i] = True # говор, что эта буква секрета уже юзана

        for i in range(5): # Ищем буквы, которые есть в слове, но стоят не на своем месте (желтый)
            if result[i] == 'wrong': # Проверяем только те буквы, которые еще не стали зелеными
                for j in range(5):
                    # Если буква есть в секретном слове и она еще не юзана
                    if not secret_used[j] and guess_word[i] == secret_word[j]:
                        result[i] = 'wrong_spot'
                        secret_used[j] = True # помечаем как юзанную
                        break # к следующей букве ввода
        return result