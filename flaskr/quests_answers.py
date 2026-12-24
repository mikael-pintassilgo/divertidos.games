"""Проверка ответов игрока.

Никаких жёстко прописанных «алиасов» в коде: допустимые ответы хранятся в БД
(колонка `answers`, варианты через «|») и сравниваются после нормализации.
"""
import unicodedata

ANSWER_SEPARATOR = '|'


def normalize(text):
    """Привести текст к виду, в котором регистр, пунктуация и акценты
    не мешают сравнению.

    * регистр не важен («Sobreiro» == «sobreiro»);
    * ё == е;
    * у латинских букв акценты отбрасываются («Bestäubung» == «bestaubung»,
      «polinização» == «polinizacao»); кириллица и деванагари не страдают;
    * всё, что не буква, не знак (матра) и не цифра, считается пробелом.
    """
    text = (text or '').casefold().replace('ё', 'е')
    kept = []
    for char in unicodedata.normalize('NFKD', text):
        if (
            unicodedata.combining(char)
            and kept
            and 'LATIN' in unicodedata.name(kept[-1], '')
        ):
            continue
        kept.append(char)
    text = unicodedata.normalize('NFKC', ''.join(kept))
    text = ''.join(
        char if unicodedata.category(char)[0] in 'LMN' else ' '
        for char in text
    )
    return ' '.join(text.split())


def split_answers(value):
    """'cork oak|cork|sobreiro' -> ['cork oak', 'cork', 'sobreiro']."""
    return [
        part.strip()
        for part in (value or '').split(ANSWER_SEPARATOR)
        if part.strip()
    ]


def is_correct(guess, accepted_answers):
    """Верен ли ответ игрока.

    Ответ принимается, если допустимый вариант совпал с ним целиком или
    входит в него целыми словами: «the cork oak» подходит к «cork oak».
    Обратное не работает — «о» не подойдёт к «опыление».
    """
    padded = f' {normalize(guess)} '
    if padded.strip() == '':
        return False
    for answer in accepted_answers:
        candidate = normalize(answer)
        if candidate and f' {candidate} ' in padded:
            return True
    return False
