"""Вся работа с фотографиями квестов — только здесь.

Договорённость: в БД (wq_quest.image) хранится ТОЛЬКО имя файла, например
'parque-polis.jpg'. Сами файлы лежат в static/img/quests/.

Шаблоны никогда не собирают путь сами, а вызывают `quest_image(quest.image)`.
Если файла нет (или поле пустое), вместо него показывается placeholder.svg,
поэтому страница не «ломается» из-за отсутствующей фотографии.

Чтобы позже перейти на несколько фото, облако или CDN, достаточно
изменить функции этого модуля.
"""
from pathlib import Path

from flask import current_app, url_for

IMAGE_SUBDIR = 'img/quests'
PLACEHOLDER = 'placeholder.svg'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
MAX_IMAGE_BYTES = 5 * 1024 * 1024


def _folder():
    return Path(current_app.static_folder) / IMAGE_SUBDIR


def image_url(filename):
    """URL фотографии квеста или заглушки, если файла нет."""
    if filename:
        name = Path(filename).name  # на случай «../» в БД
        if (_folder() / name).is_file():
            return url_for('static', filename=f'{IMAGE_SUBDIR}/{name}')
    return url_for('static', filename=f'{IMAGE_SUBDIR}/{PLACEHOLDER}')


def photo_url(filename):
    """URL необязательной фотографии или None.

    В отличие от image_url, заглушка не подставляется: если фото не задано
    (или файла нет), на странице не показывается ничего.
    """
    if filename:
        name = Path(filename).name
        if (_folder() / name).is_file():
            return url_for('static', filename=f'{IMAGE_SUBDIR}/{name}')
    return None


def check_image(file_storage):
    """Проверить загруженную фотографию. Возвращает расширение.

    ValueError — если файл не подходит (формат или размер).
    """
    original = file_storage.filename or ''
    extension = original.rsplit('.', 1)[-1].lower() if '.' in original else ''
    if extension not in ALLOWED_EXTENSIONS:
        allowed = ', '.join(sorted(ALLOWED_EXTENSIONS))
        raise ValueError(f'Photo must be one of: {allowed}.')

    file_storage.stream.seek(0, 2)
    size = file_storage.stream.tell()
    file_storage.stream.seek(0)
    if size > MAX_IMAGE_BYTES:
        raise ValueError('Photo is larger than 5 MB.')
    return extension


def save_image(file_storage, stem):
    """Сохранить загруженную фотографию как <stem>.<расширение>.

    Имя файла строится из `stem` (его задаёт код: slug квеста,
    'slug-r5' для загадки), а не из имени, которое прислал браузер, —
    так нельзя записать файл в чужое место. SVG не разрешён намеренно
    (в нём может быть скрипт).

    Возвращает имя файла для колонки image. ValueError — если файл
    не подходит.
    """
    extension = check_image(file_storage)
    folder = _folder()
    folder.mkdir(parents=True, exist_ok=True)
    name = f'{stem}.{extension}'
    file_storage.save(folder / name)
    return name
