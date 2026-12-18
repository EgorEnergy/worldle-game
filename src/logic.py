"""
Модуль чистой логики игры. Сравнивает слова.
Теперь поддерживает слова любой длины (4, 5, 6 и т.д.), а не только 5 букв
"""


class GameLogic:
    """
    Класс со статическим методом проверки слов
    Статический метод не требует создания экземпляра класса
    """

    @staticmethod
    def check_word(secret_word: str, guess_word: str) -> list[str]:
        """
        Сравнивает загаданное слово с введённым пользователем

        Аргументы:
            secret_word (str): Секретное слово (любой длины).
            guess_word (str): Попытка игрока.

        Возвращает:
            list[str]: Список статусов длиной len(secret_word):
                'correct'    — буква на своём месте (зелёная)
                'wrong_spot' — буква есть в слове, но не на этом месте (жёлтая)
                'wrong'      — буквы нет в слове (серая)
        """
        secret_word = secret_word.upper() # Приводим к верхнему регистру для регистронезависимости
        guess_word = guess_word.upper()

        length = len(secret_word) # Длина слова теперь динамич
        result = ['wrong'] * length # Изначально считаем все буквы неправ
        secret_used = [False] * length # смотрим, какие буквы секр слова уже учтены (для дубликов)

        for i in range(length): # Точные совпадения (зелёный цвет)
            if i < len(guess_word) and guess_word[i] == secret_word[i]:
                result[i] = 'correct'
                secret_used[i] = True

        for i in range(length): # Буквы есть в слове, но стоят на других местах (жёлтый цвет)
            if i < len(guess_word) and result[i] == 'wrong':
                for j in range(length):
                    if not secret_used[j] and guess_word[i] == secret_word[j]: # Если буква ещё не юзана и совпад с буквой секрета
                        result[i] = 'wrong_spot'
                        secret_used[j] = True
                        break

        return result