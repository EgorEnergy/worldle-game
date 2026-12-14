"""
Модуль чистой логики игры.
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
        # Приводим к верхнему регистру для регистронезависимости
        secret_word = secret_word.upper()
        guess_word = guess_word.upper()

        # Длина слова теперь динамическая (вместо жёсткой пятёрки)
        length = len(secret_word)

        # Изначально считаем все буквы неправильными
        result = ['wrong'] * length

        # Отслеживаем, какие буквы секретного слова уже учтены (для дубликатов)
        secret_used = [False] * length

        # Точные совпадения (зелёный цвет)
        for i in range(length):
            if i < len(guess_word) and guess_word[i] == secret_word[i]:
                result[i] = 'correct'
                secret_used[i] = True

        # Буквы есть в слове, но стоят на других местах (жёлтый цвет)
        for i in range(length):
            if i < len(guess_word) and result[i] == 'wrong':
                for j in range(length):
                    # Если буква ещё не использована и совпадает с буквой секрета
                    if not secret_used[j] and guess_word[i] == secret_word[j]:
                        result[i] = 'wrong_spot'
                        secret_used[j] = True
                        break

        return result