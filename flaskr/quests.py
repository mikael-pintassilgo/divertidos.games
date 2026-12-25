"""Городские квесты: страницы, игровая логика и прогресс в браузере игрока.

Структура модуля:
    1. язык и форматирование      — выбранный язык, единицы, цена
    2. запросы к БД               — всё, что читает базу
    3. прогресс игрока            — состояние игры в cookie
    4. страницы                   — список, страница квеста, игра, создание

Смежные модули:
    quests_i18n.py    — тексты интерфейса (все языки рядом)
    quests_schema.sql — таблицы БД
    quests_seed.py    — начальное содержимое
    quests_images.py  — работа с фотографиями
    quests_answers.py — проверка ответов
"""
import csv
import io
import json
import random
import re
import unicodedata
from pathlib import Path

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
    Response,
    session,
)
from flask_login import current_user, login_required

from . import quests_seed
from .db import get_db
from .quests_answers import is_correct, split_answers
from .quests_i18n import COMMA_DECIMAL, DEFAULT_LANGUAGE, LANGUAGES, translate
from .quests_images import check_image, image_url, photo_url, save_image

bp = Blueprint('quests', __name__, url_prefix='/quests')

SCHEMA_FILE = Path(__file__).with_name('quests_schema.sql')
LANG_COOKIE = 'quest_lang'
PROGRESS_COOKIE = 'quest_progress'
# Chrome всё равно ограничивает срок cookie 400 днями, поэтому «бессрочность»
# достигается продлением: при каждом заходе на страницы квестов cookie
# выставляются заново (см. keep_cookies_alive).
COOKIE_MAX_AGE = 400 * 24 * 60 * 60
MAX_HINTS = 3
POINTS_COOKIE = 'quest_points'
# Баллы: за загадку и за задание — по 30, каждая открытая подсказка
# забирает 10 (три подсказки — 0 баллов).
POINTS_PER_STEP = 30
HINT_COST = 10
# Роли, которым разрешено создавать и редактировать квесты
# (названия ролей в таблице role).
EDITOR_ROLES = ('admin', 'administrator', 'auditor')
# Состояние квеста: public — в общем списке; private — только по ссылке;
# in_progress — «в работе»: квест в списке есть, но обычным игрокам начать
# его нельзя; роли из EDITOR_ROLES проходят его как обычно.
VISIBILITIES = ('public', 'private', 'in_progress')


# ===========================================================================
# 0. Создание таблиц
# ===========================================================================
def init_quest_db():
    """Создать таблицы (если их нет) и один раз загрузить начальный контент.

    Вызывается при старте приложения из create_app (см. __init__.py), а не
    на каждый запрос.
    """
    db = get_db()
    db.executescript(SCHEMA_FILE.read_text(encoding='utf-8'))
    # Для баз, созданных до появления фото загадок и заданий.
    _ensure_column(db, 'wq_riddle', 'image', 'TEXT')
    _ensure_column(db, 'wq_challenge', 'image', 'TEXT')
    # Для баз, созданных до появления видимости квестов.
    _ensure_column(
        db, 'wq_quest', 'visibility', "TEXT NOT NULL DEFAULT 'public'"
    )
    db.commit()
    if db.execute('SELECT 1 FROM wq_city LIMIT 1').fetchone() is None:
        quests_seed.load(db)


def _ensure_column(db, table, column, definition):
    columns = {row['name'] for row in db.execute(f'PRAGMA table_info({table})')}
    if column not in columns:
        db.execute(f'ALTER TABLE {table} ADD COLUMN {column} {definition}')


# ===========================================================================
# 1. Язык и форматирование
# ===========================================================================
def _language():
    """Язык: из cookie, иначе из заголовка браузера, иначе английский."""
    code = request.cookies.get(LANG_COOKIE)
    if code in LANGUAGES:
        return code
    best = request.accept_languages.best_match(list(LANGUAGES))
    return best or DEFAULT_LANGUAGE


@bp.app_context_processor
def inject_quest_helpers():
    """Переменные, доступные во всех шаблонах."""
    lang = _language()
    return {
        'quest_lang': lang,
        'quest_languages': LANGUAGES,
        # qt('btn_start'), qt('hint_n', n=2)
        'qt': lambda key, **params: translate(key, lang, **params),
        'quest_hint_cost': HINT_COST,
        'quest_step_points': POINTS_PER_STEP,
    }


bp.add_app_template_global(image_url, name='quest_image')
# Необязательное фото: None, если не задано.
bp.add_app_template_global(photo_url, name='quest_photo')


def _is_paid(price):
    """Квест платный, если задана цена больше нуля."""
    return bool(price) and price > 0


bp.add_app_template_global(_is_paid, name='quest_is_paid')


@bp.app_template_global()
def quest_distance(meters):
    if meters is None:
        return '—'
    lang = _language()
    if meters < 1000:
        return f"{meters} {translate('unit_m', lang)}"
    text = f'{round(meters / 1000, 1):g}'
    if lang in COMMA_DECIMAL:
        text = text.replace('.', ',')
    return f"{text} {translate('unit_km', lang)}"


@bp.app_template_global()
def quest_duration(minutes):
    if minutes is None:
        return '—'
    lang = _language()
    hours, rest = divmod(minutes, 60)
    parts = []
    if hours:
        parts.append(f"{hours} {translate('unit_h', lang)}")
    if rest or not hours:
        parts.append(f"{rest} {translate('unit_min', lang)}")
    return ' '.join(parts)


@bp.app_template_global()
def quest_price(price):
    text = f'€{price:.2f}'
    return text.replace('.', ',') if _language() in COMMA_DECIMAL else text


def _safe_next(target):
    """Адрес для возврата после смены языка. Только внутри сайта."""
    if (
        target
        and target.startswith('/')
        and not target.startswith('//')
        and '\\' not in target
        and '\n' not in target
        and '\r' not in target
    ):
        return target.rstrip('?') or url_for('quests.index')
    return url_for('quests.index')


@bp.route('/language/<lang>')
def set_language(lang):
    if lang not in LANGUAGES:
        abort(404)
    response = redirect(_safe_next(request.args.get('next')))
    _set_cookie(response, LANG_COOKIE, lang)
    return response


# ===========================================================================
# 2. Запросы к БД
# ===========================================================================
def _localized(fields, own, fallback):
    """SELECT-фрагмент: поле на языке игрока, а если пусто — английское.

    `own` и `fallback` — псевдонимы двух JOIN-ов одной *_text таблицы.
    """
    return ', '.join(
        f"COALESCE(NULLIF({own}.{field}, ''), {fallback}.{field}) AS {field}"
        for field in fields
    )


QUEST_SELECT = f"""
SELECT q.id, q.slug, q.image, q.price, q.distance_m, q.duration_min,
       q.city_id, q.visibility,
       COALESCE(NULLIF(cl.name, ''), ce.name) AS city_name,
       COALESCE(NULLIF(tl.title, ''), te.title, q.slug) AS title,
       {_localized(('description', 'route', 'start_point'), 'tl', 'te')},
       (SELECT COUNT(*) FROM wq_riddle r WHERE r.quest_id = q.id)
           AS stop_count
FROM wq_quest q
LEFT JOIN wq_city_text  cl ON cl.city_id = q.city_id  AND cl.lang = :lang
LEFT JOIN wq_city_text  ce ON ce.city_id = q.city_id  AND ce.lang = 'en'
LEFT JOIN wq_quest_text tl ON tl.quest_id = q.id      AND tl.lang = :lang
LEFT JOIN wq_quest_text te ON te.quest_id = q.id      AND te.lang = 'en'
"""

RIDDLE_FIELDS = ('question', 'hint1', 'hint2', 'hint3')
CHALLENGE_FIELDS = ('question', 'hint1', 'hint2', 'hint3', 'fact', 'season')


def _get_cities(db, lang):
    return db.execute(
        "SELECT c.id, COALESCE(NULLIF(cl.name, ''), ce.name) AS name "
        'FROM wq_city c '
        'LEFT JOIN wq_city_text cl ON cl.city_id = c.id AND cl.lang = ? '
        "LEFT JOIN wq_city_text ce ON ce.city_id = c.id AND ce.lang = 'en' "
        'ORDER BY c.id',
        (lang,),
    ).fetchall()


def _get_quest(db, quest_id, lang):
    quest = db.execute(
        QUEST_SELECT + ' WHERE q.id = :id', {'lang': lang, 'id': quest_id}
    ).fetchone()
    if quest is None:
        abort(404)
    return quest


def _get_riddles(db, quest_id):
    """Загадки квеста в порядке riddle_order; has_task — есть ли задание."""
    return db.execute(
        'SELECT r.id, r.riddle_order, r.image, '
        'EXISTS (SELECT 1 FROM wq_challenge c WHERE c.riddle_id = r.id) '
        '    AS has_task '
        'FROM wq_riddle r WHERE r.quest_id = ? ORDER BY r.riddle_order',
        (quest_id,),
    ).fetchall()


def _get_riddle_text(db, riddle_id, lang):
    return db.execute(
        f"""SELECT {_localized(RIDDLE_FIELDS, 'tl', 'te')}
            FROM wq_riddle r
            LEFT JOIN wq_riddle_text tl
                   ON tl.riddle_id = r.id AND tl.lang = :lang
            LEFT JOIN wq_riddle_text te
                   ON te.riddle_id = r.id AND te.lang = 'en'
            WHERE r.id = :id""",
        {'lang': lang, 'id': riddle_id},
    ).fetchone()


def _get_challenge_ids(db, riddle_id):
    return [
        row['id']
        for row in db.execute(
            'SELECT id FROM wq_challenge WHERE riddle_id = ? ORDER BY id',
            (riddle_id,),
        )
    ]


def _get_challenge_text(db, challenge_id, lang):
    return db.execute(
        f"""SELECT c.image, {_localized(CHALLENGE_FIELDS, 'tl', 'te')}
            FROM wq_challenge c
            LEFT JOIN wq_challenge_text tl
                   ON tl.challenge_id = c.id AND tl.lang = :lang
            LEFT JOIN wq_challenge_text te
                   ON te.challenge_id = c.id AND te.lang = 'en'
            WHERE c.id = :id""",
        {'lang': lang, 'id': challenge_id},
    ).fetchone()


def _get_accepted_answers(db, table, key_column, key):
    """Все допустимые ответы на ВСЕХ языках (table/key_column — константы)."""
    rows = db.execute(
        f'SELECT answers FROM {table} WHERE {key_column} = ?', (key,)
    )
    return [answer for row in rows for answer in split_answers(row['answers'])]


# ===========================================================================
# 3. Прогресс игрока (cookie)
# ===========================================================================
# Состояние одного квеста:
#   n     — номер текущей загадки (с нуля)
#   step  — riddle | riddle_ok | task | fact | done
#   hints — сколько подсказок открыто на текущем шаге
#   task  — id выбранного (случайно) дополнительного задания
#   pts   — баллы, набранные в текущем прохождении этого квеста
#   gain  — баллы за последний правильный ответ (для экрана «Ура!»)
#
# Где хранится прогресс:
#   * всегда — в cookie браузера (работает без регистрации):
#       quest_progress = {id квеста: состояние}, quest_points = общий счёт;
#   * если игрок вошёл в аккаунт — ещё и в БД (wq_progress, wq_player).
#     Для вошедшего игрока главная копия — в БД, поэтому прогресс
#     совпадает на всех его устройствах. Локальный прогресс, которого
#     в аккаунте ещё нет (игрок играл до регистрации), переносится в аккаунт.
STEPS = ('riddle', 'riddle_ok', 'task', 'fact', 'done')
# Номер шага на экране «1 / 9»: загадка, задание и факт — три шага.
STEP_NUMBER = {'riddle': 1, 'riddle_ok': 1, 'task': 2, 'fact': 3}


def _set_cookie(response, name, value):
    response.set_cookie(
        name,
        value,
        max_age=COOKIE_MAX_AGE,
        samesite='Lax',
        httponly=True,
        secure=request.is_secure,
    )


@bp.after_app_request
def keep_cookies_alive(response):
    """Продлевать cookie языка, прогресса и баллов при заходе на квесты."""
    if request.blueprint != 'quests' or request.method != 'GET':
        return response
    already_set = {
        header.split('=', 1)[0]
        for header in response.headers.getlist('Set-Cookie')
    }
    for name in (LANG_COOKIE, PROGRESS_COOKIE, POINTS_COOKIE):
        value = request.cookies.get(name)
        if value is None or name in already_set:
            continue
        if name == LANG_COOKIE and value not in LANGUAGES:
            continue
        _set_cookie(response, name, value)
    return response


def _int(value, default=0):
    if isinstance(value, bool):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _read_cookie_progress():
    try:
        data = json.loads(request.cookies.get(PROGRESS_COOKIE, '{}'))
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def _read_cookie_points():
    return max(_int(request.cookies.get(POINTS_COOKIE)), 0)


def _sanitize(raw):
    """Привести состояние из cookie/БД к известному виду. None — мусор."""
    if not isinstance(raw, dict) or raw.get('step') not in STEPS:
        return None
    task = raw.get('task')
    return {
        'n': max(_int(raw.get('n')), 0),
        'step': raw['step'],
        'hints': min(max(_int(raw.get('hints')), 0), MAX_HINTS),
        'task': task if isinstance(task, int) and not isinstance(task, bool)
        else None,
        'pts': max(_int(raw.get('pts')), 0),
        'gain': max(_int(raw.get('gain')), 0),
    }


def _write_account_state(db, user_id, quest_id, state):
    db.execute(
        'INSERT INTO wq_progress (user_id, quest_id, state, updated) '
        'VALUES (?, ?, ?, CURRENT_TIMESTAMP) '
        'ON CONFLICT (user_id, quest_id) DO UPDATE SET '
        'state = excluded.state, updated = CURRENT_TIMESTAMP',
        (user_id, quest_id, json.dumps(state, separators=(',', ':'))),
    )


def _write_account_points(db, user_id, points):
    db.execute(
        'INSERT INTO wq_player (user_id, points) VALUES (?, ?) '
        'ON CONFLICT (user_id) DO UPDATE SET points = excluded.points',
        (user_id, points),
    )


def _load_progress(db):
    """Прогресс игрока: ({id квеста (str): состояние}, общий счёт)."""
    progress = _read_cookie_progress()
    points = _read_cookie_points()
    if not current_user.is_authenticated:
        return progress, points

    user_id = current_user.id
    account = {}
    for row in db.execute(
        'SELECT quest_id, state FROM wq_progress WHERE user_id = ?',
        (user_id,),
    ):
        try:
            state = _sanitize(json.loads(row['state']))
        except ValueError:
            state = None
        if state:
            account[str(row['quest_id'])] = state

    changed = False
    # Играл до входа в аккаунт: переносим локальный прогресс в аккаунт.
    for quest_id, raw in progress.items():
        state = _sanitize(raw)
        if str(quest_id).isdigit() and state and quest_id not in account:
            account[quest_id] = state
            _write_account_state(db, user_id, int(quest_id), state)
            changed = True

    row = db.execute(
        'SELECT points FROM wq_player WHERE user_id = ?', (user_id,)
    ).fetchone()
    if row is None:
        _write_account_points(db, user_id, points)
        changed = True
    else:
        points = row['points']

    if changed:
        db.commit()
    return account, points


def _save_progress(
    response, db, progress, points, quest_id, state, old_points
):
    """Записать состояние: в cookie всегда, в БД — для вошедших игроков."""
    changed = progress.get(str(quest_id)) != state or points != old_points
    progress[str(quest_id)] = state
    _set_cookie(
        response,
        PROGRESS_COOKIE,
        json.dumps(progress, separators=(',', ':')),
    )
    _set_cookie(response, POINTS_COOKIE, str(points))
    if current_user.is_authenticated and changed:
        _write_account_state(db, current_user.id, quest_id, state)
        _write_account_points(db, current_user.id, points)
        db.commit()


def _status(raw_state):
    """'new' | 'progress' | 'done' по сырому значению из cookie."""
    if not isinstance(raw_state, dict):
        return 'new'
    return 'done' if raw_state.get('step') == 'done' else 'progress'


def _new_state():
    return {
        'n': 0, 'step': 'riddle', 'hints': 0, 'task': None,
        'pts': 0, 'gain': 0,
    }


def _clean_state(raw, total):
    """Проверить состояние (cookie можно подделать). None — мусор."""
    state = _sanitize(raw)
    if state is None:
        return None
    if state['step'] == 'done' or state['n'] >= total:
        state.update(n=total, step='done', hints=0, task=None)
    return state


def _next_riddle(state, total):
    state.update(
        n=state['n'] + 1, step='riddle', hints=0, task=None, gain=0
    )
    if state['n'] >= total:
        state.update(n=total, step='done')


def _repair_state(db, state, riddles):
    """Согласовать состояние с БД: задание выбрано и существует.

    Задание выбирается случайно из всех заданий загадки ОДИН раз и
    запоминается, поэтому обновление страницы его не меняет.
    """
    if state['step'] not in ('task', 'fact'):
        return
    ids = _get_challenge_ids(db, riddles[state['n']]['id'])
    if not ids:  # задание удалили из БД — идём к следующей загадке
        _next_riddle(state, len(riddles))
    elif state['task'] not in ids:
        state['task'] = random.choice(ids)


def _step_counts(riddles):
    """Сколько экранов-«шагов» у каждой загадки (загадка+задание+факт)."""
    return [3 if riddle['has_task'] else 1 for riddle in riddles]


# ---- переходы состояния ---------------------------------------------------
def _open_hint(state, available):
    if state['step'] in ('riddle', 'task'):
        state['hints'] = min(state['hints'] + 1, available)


def _award(state):
    """Баллы за верный ответ: 30 минус 10 за каждую открытую подсказку."""
    gain = max(POINTS_PER_STEP - HINT_COST * state['hints'], 0)
    state['pts'] += gain
    state['gain'] = gain
    return gain


def _submit_answer(db, state, riddles, guess):
    """Проверить ответ. Возвращает начисленные баллы или None, если неверно.

    Баллы начисляются в момент перехода к следующему шагу, поэтому
    повторная отправка той же формы их не удвоит.
    """
    if state['step'] == 'riddle':
        riddle_id = riddles[state['n']]['id']
        accepted = _get_accepted_answers(
            db, 'wq_riddle_text', 'riddle_id', riddle_id
        )
        if not is_correct(guess, accepted):
            return None
        gain = _award(state)
        state.update(step='riddle_ok', hints=0)
        return gain
    if state['step'] == 'task':
        accepted = _get_accepted_answers(
            db, 'wq_challenge_text', 'challenge_id', state['task']
        )
        if not is_correct(guess, accepted):
            return None
        gain = _award(state)
        state.update(step='fact', hints=0)
        return gain
    return 0


def _advance(db, state, riddles):
    """Кнопка «Далее»."""
    if state['step'] == 'riddle_ok':
        ids = _get_challenge_ids(db, riddles[state['n']]['id'])
        if ids:
            state.update(step='task', hints=0, task=random.choice(ids))
        else:
            _next_riddle(state, len(riddles))
    elif state['step'] == 'fact':
        _next_riddle(state, len(riddles))


# ---- аналитика (GTM / GA4) --------------------------------------------------
# События складываются в dataLayer. Шаги игры — обычные POST + redirect, поэтому
# события, случившиеся при POST (подсказка, ответ, финиш), ждут в session и
# уходят в страницу, на которую игрока перенаправили. Текст ответа игрока в
# GA4 НЕ отправляется (см. ANALYTICS.md): он пишется в нашу БД, wq_answer_log.
EVENTS_KEY = 'wq_events'
ANSWER_LOG_MAX = 200


def _event_base(quest):
    return {
        'quest_id': quest['id'],
        'quest_slug': quest['slug'],
        'quest_lang': _language(),
    }


def _queue_event(quest, name, **params):
    events = list(session.get(EVENTS_KEY, []))
    events.append({'event': name, **_event_base(quest), **params})
    session[EVENTS_KEY] = events[-20:]


def _pop_events():
    return session.pop(EVENTS_KEY, [])


def _step_info(riddles, state):
    """quest_step_kind / quest_step_number / quest_steps_total для событий."""
    counts = _step_counts(riddles)
    total = sum(counts)
    if state['step'] == 'done':
        number = total
    else:
        number = sum(counts[: state['n']]) + STEP_NUMBER.get(state['step'], 0)
    return {
        'quest_step_kind': state['step'],
        'quest_step_number': number,
        'quest_steps_total': total,
    }


def _log_answer(db, quest_id, riddles, state, guess, correct, lang):
    """Записать ответ игрока (для улучшения списка синонимов)."""
    guess = ' '.join(guess.split())[:ANSWER_LOG_MAX]
    if not guess or state['step'] not in ('riddle', 'task'):
        return
    riddle_id = riddles[state['n']]['id']
    challenge_id = state['task'] if state['step'] == 'task' else None
    db.execute(
        'INSERT INTO wq_answer_log (quest_id, riddle_id, challenge_id, kind,'
        ' lang, answer, correct, hints) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
        (
            quest_id, riddle_id, challenge_id,
            'task' if challenge_id else 'riddle',
            lang, guess, int(correct), state['hints'],
        ),
    )
    db.commit()


# ===========================================================================
# 4. Страницы
# ===========================================================================
@bp.route('/')
def index():
    lang = _language()
    db = get_db()
    cities = _get_cities(db, lang)

    city_id = request.args.get('city', type=int)
    if city_id not in {city['id'] for city in cities}:
        city_id = None

    rows = db.execute(
        QUEST_SELECT
        + " WHERE (q.visibility != 'private' OR :editor) "
        'AND (:city IS NULL OR q.city_id = :city) '
        'ORDER BY q.city_id, q.id',
        {'lang': lang, 'city': city_id, 'editor': int(_can_edit())},
    ).fetchall()

    # Квесты, сгруппированные по городам: [(название города, [квесты])]
    groups = []
    for quest in rows:
        if not groups or groups[-1][0] != quest['city_id']:
            groups.append((quest['city_id'], quest['city_name'], []))
        groups[-1][2].append(quest)

    progress, points = _load_progress(db)
    statuses = {
        int(quest_id): _status(raw)
        for quest_id, raw in progress.items()
        if str(quest_id).isdigit()
    }
    return render_template(
        'quests/index.html',
        cities=cities,
        selected_city=city_id,
        groups=groups,
        statuses=statuses,
        points=points,
    )


@bp.route('/<int:quest_id>/view')
def view(quest_id):
    db = get_db()
    quest = _get_quest(db, quest_id, _language())
    progress, _points = _load_progress(db)
    status = _status(progress.get(str(quest_id)))
    response = current_app.make_response(
        render_template(
            'quests/view.html',
            quest=quest,
            status=status,
            paid=_is_paid(quest['price']),
            analytics_events=[
                {
                    'event': 'quest_view',
                    **_event_base(quest),
                    'quest_status': status,
                }
            ],
        )
    )
    return _noindex_if_private(response, quest)


@bp.post('/<int:quest_id>/restart')
def restart(quest_id):
    """«Пройти снова»: начать квест с первой загадки."""
    db = get_db()
    quest = _get_quest(db, quest_id, DEFAULT_LANGUAGE)  # 404, если нет
    if _locked(quest):
        return redirect(url_for('quests.view', quest_id=quest_id))
    _queue_event(quest, 'quest_start', quest_restart=True)
    response = redirect(url_for('quests.play', quest_id=quest_id))
    progress, points = _load_progress(db)
    _save_progress(
        response, db, progress, points, quest_id, _new_state(), points
    )
    return response


@bp.route('/<int:quest_id>/play', methods=('GET', 'POST'))
def play(quest_id):
    lang = _language()
    db = get_db()
    quest = _get_quest(db, quest_id, lang)
    view_url = url_for('quests.view', quest_id=quest_id)

    # Пока оплата не реализована, платный квест нельзя пройти в обход
    # кнопки «Оплатить»; пустой квест проходить нечего.
    riddles = _get_riddles(db, quest_id)
    if (
        _is_paid(quest['price'])
        or not riddles
        or _locked(quest)
    ):
        return redirect(view_url)

    progress, points = _load_progress(db)
    old_points = points
    if progress.get(str(quest_id)) is None:
        _queue_event(quest, 'quest_start', quest_restart=False)
    state = _clean_state(progress.get(str(quest_id)), len(riddles))
    state = state or _new_state()
    _repair_state(db, state, riddles)

    step = state['step']
    texts = None
    if step == 'riddle':
        texts = _get_riddle_text(db, riddles[state['n']]['id'], lang)
    elif step in ('task', 'fact'):
        texts = _get_challenge_text(db, state['task'], lang)
    all_hints = (
        [texts[key] for key in ('hint1', 'hint2', 'hint3') if texts[key]]
        if texts is not None
        else []
    )

    if request.method == 'POST':
        action = request.form.get('action')
        wrong = False
        before = dict(state)
        info = _step_info(riddles, before)
        if action == 'hint':
            _open_hint(state, len(all_hints))
            if state['hints'] > before['hints']:
                _queue_event(
                    quest, 'quest_hint_open', **info, quest_hint_number=state['hints']
                )
        elif action == 'answer':
            guess = request.form.get('answer', '')
            gain = _submit_answer(db, state, riddles, guess)
            wrong = gain is None
            points += gain or 0
            if before['step'] in ('riddle', 'task'):
                _log_answer(
                    db, quest_id, riddles, before, guess, not wrong, lang
                )
                _queue_event(
                    quest, 'quest_answer_submit', **info,
                    quest_correct=not wrong, quest_hints_used=before['hints'],
                    quest_points_gain=gain or 0,
                )
        elif action == 'next':
            _advance(db, state, riddles)
            if state['step'] == 'done' and before['step'] != 'done':
                _queue_event(quest, 'quest_complete', quest_points=state['pts'])
        # Post/Redirect/Get: обновление страницы не отправит форму повторно.
        response = redirect(
            url_for('quests.play', quest_id=quest_id, wrong=1 if wrong else None)
        )
        _save_progress(
            response, db, progress, points, quest_id, state, old_points
        )
        return response

    # Необязательная фотография: после отгаданной загадки и у факта.
    photo = None
    if step == 'riddle_ok':
        photo = photo_url(riddles[state['n']]['image'])
    elif step == 'fact':
        photo = photo_url(texts['image'])

    counts = _step_counts(riddles)
    events = _pop_events()
    events.append(
        {
            'event': 'quest_step_view',
            **_event_base(quest),
            **_step_info(riddles, state),
        }
    )
    response = current_app.make_response(
        render_template(
            'quests/task/view.html',
            quest=quest,
            step=step,
            texts=texts,
            photo=photo,
            # В страницу попадают только уже открытые подсказки.
            shown_hints=all_hints[: state['hints']],
            hints_total=len(all_hints),
            wrong=request.args.get('wrong') == '1'
            and step in ('riddle', 'task'),
            step_number=(
                sum(counts[: state['n']]) + STEP_NUMBER.get(step, 0)
            ),
            steps_total=sum(counts),
            quest_points=state['pts'],
            quest_points_max=POINTS_PER_STEP
            * sum(2 if r['has_task'] else 1 for r in riddles),
            gain=state['gain'],
            analytics_events=events,
        )
    )
    _save_progress(
        response, db, progress, points, quest_id, state, old_points
    )
    return _noindex_if_private(response, quest)


def _locked(quest):
    """Квест «в работе» закрыт для игры всем, кроме редакторов."""
    return quest['visibility'] == 'in_progress' and not _can_edit()


def _noindex_if_private(response, quest):
    """Закрытый квест не должен попадать в поисковики."""
    if quest['visibility'] == 'private':
        response.headers['X-Robots-Tag'] = 'noindex, nofollow'
    return response


# ---- создание и редактирование квеста ---------------------------------------
def _can_edit():
    """Создавать и редактировать квесты могут только пользователи с ролью
    из EDITOR_ROLES (у модели User есть метод has_role)."""
    if not current_user.is_authenticated:
        return False
    has_role = getattr(current_user, 'has_role', None)
    return bool(has_role) and any(has_role(role) for role in EDITOR_ROLES)


bp.add_app_template_global(_can_edit, name='quest_can_edit')


def _slugify(text):
    ascii_text = (
        unicodedata.normalize('NFKD', text)
        .encode('ascii', 'ignore')
        .decode()
        .lower()
    )
    return re.sub(r'[^a-z0-9]+', '-', ascii_text).strip('-')


def _optional_number(form, name, cast, errors):
    raw = form.get(name, '').strip().replace(',', '.')
    if not raw:
        return None
    try:
        value = cast(raw)
    except ValueError:
        errors.append(f'“{name}” must be a number.')
        return None
    if value < 0:
        errors.append(f'“{name}” cannot be negative.')
    return value


@bp.route('/new', methods=('GET', 'POST'))
@login_required
def create():
    if not _can_edit():
        abort(403)
    db = get_db()
    cities = _get_cities(db, _language())

    if request.method == 'POST':
        form = request.form
        errors = []

        # Тексты: строка для языка создаётся, если указан заголовок.
        texts = {}
        for code in LANGUAGES:
            title = form.get(f'title_{code}', '').strip()
            if title:
                texts[code] = (
                    title,
                    form.get(f'description_{code}', '').strip() or None,
                    form.get(f'route_{code}', '').strip() or None,
                    form.get(f'start_point_{code}', '').strip() or None,
                )
        if 'en' not in texts:
            errors.append('The English title is required.')
        elif texts['en'][3] is None:
            errors.append('The English start point is required.')

        # Город: существующий или новый (названия на разных языках).
        city_id = form.get('city_id', type=int)
        new_city = {
            code: form.get(f'city_{code}', '').strip() for code in LANGUAGES
        }
        new_city = {code: name for code, name in new_city.items() if name}
        if city_id is None:
            if 'en' not in new_city:
                errors.append(
                    'Choose a city or enter the English name of a new one.'
                )
        elif city_id not in {city['id'] for city in cities}:
            errors.append('Unknown city.')

        slug = _slugify(form.get('slug', '') or texts.get('en', ('',))[0])
        if not slug:
            errors.append('A slug (latin letters, digits, dashes) is required.')
        elif db.execute(
            'SELECT 1 FROM wq_quest WHERE slug = ?', (slug,)
        ).fetchone():
            errors.append(f'A quest with the slug “{slug}” already exists.')

        visibility = form.get('visibility', 'public')
        if visibility not in VISIBILITIES:
            errors.append('Unknown quest status.')

        price = _optional_number(form, 'price', float, errors)
        distance = _optional_number(form, 'distance_m', int, errors)
        duration = _optional_number(form, 'duration_min', int, errors)

        photo = request.files.get('image')
        image_name = None
        if not errors and photo and photo.filename:
            try:
                image_name = save_image(photo, slug)
            except ValueError as error:
                errors.append(str(error))

        if not errors:
            if city_id is None:
                city_id = db.execute(
                    'INSERT INTO wq_city DEFAULT VALUES'
                ).lastrowid
                db.executemany(
                    'INSERT INTO wq_city_text (city_id, lang, name) '
                    'VALUES (?, ?, ?)',
                    [(city_id, code, name) for code, name in new_city.items()],
                )
            quest_id = db.execute(
                'INSERT INTO wq_quest '
                '(city_id, slug, image, distance_m, duration_min, price, '
                'visibility) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (
                    city_id, slug, image_name, distance, duration, price,
                    visibility,
                ),
            ).lastrowid
            db.executemany(
                'INSERT INTO wq_quest_text '
                '(quest_id, lang, title, description, route, start_point) '
                'VALUES (?, ?, ?, ?, ?, ?)',
                [(quest_id, code, *values) for code, values in texts.items()],
            )
            db.commit()
            flash('Quest created. Add riddles and tasks to the database.')
            return redirect(url_for('quests.view', quest_id=quest_id))

        for error in errors:
            flash(error)

    return render_template('quests/create.html', cities=cities)


# ---- редактирование существующего квеста ---------------------------------
# Страница редактирует ВСЕ данные квеста за одно сохранение:
#   wq_quest + wq_quest_text   — сам квест и его тексты на всех языках
#   wq_city_text               — названия города (город общий для квестов)
#   wq_riddle + wq_riddle_text — загадки
#   wq_challenge + _text       — дополнительные задания загадок
#
# Имена полей формы:
#   q-<поле>, q-<поле>-<язык>          квест
#   city-name-<язык>                   название города
#   r-<ключ>-<поле>[-<язык>]           загадка
#   c-<ключ>-<поле>[-<язык>]           задание
# <ключ> — id из БД (например 3) или n1, n2… у новых блоков, которые
# страница создаёт скриптом quest-edit.js.
QUEST_TEXT_FIELDS = ('title', 'description', 'route', 'start_point')
RIDDLE_TEXT_FIELDS = ('question', 'hint1', 'hint2', 'hint3', 'answers')
CHALLENGE_TEXT_FIELDS = RIDDLE_TEXT_FIELDS + ('fact', 'season')
# Эти колонки в БД NOT NULL, остальные при пустом значении хранят NULL.
NOT_NULL_FIELDS = {'title', 'question', 'answers'}
SLUG_RE = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def _blank_texts(fields):
    return {code: {field: '' for field in fields} for code in LANGUAGES}


def _texts_by_owner(db, table, key_column, owner_ids, fields):
    """{id владельца: {язык: {поле: текст}}} — со всеми языками и полями."""
    result = {owner: _blank_texts(fields) for owner in owner_ids}
    if not owner_ids:
        return result
    marks = ', '.join('?' * len(owner_ids))
    rows = db.execute(
        f'SELECT * FROM {table} WHERE {key_column} IN ({marks})',
        list(owner_ids),
    )
    for row in rows:
        if row['lang'] in LANGUAGES:
            result[row[key_column]][row['lang']] = {
                field: row[field] or '' for field in fields
            }
    return result


def _blank_riddle(key):
    return {
        'key': key, 'id': None, 'order': '', 'image': None,
        'texts': _blank_texts(RIDDLE_TEXT_FIELDS), 'challenges': [],
    }


def _blank_challenge(key, riddle_key):
    return {
        'key': key, 'id': None, 'riddle_key': riddle_key, 'image': None,
        'texts': _blank_texts(CHALLENGE_TEXT_FIELDS),
    }


def _form_keys(form, prefix, marker):
    """Ключи блоков, присутствующих в форме, в порядке появления."""
    pattern = re.compile(rf'{prefix}-(\d+|n\d+)-{marker}')
    keys = []
    for name in form:
        match = pattern.fullmatch(name)
        if match and match.group(1) not in keys:
            keys.append(match.group(1))
    return keys


def _edit_model(db, quest_id, form):
    """Данные для страницы: из БД плюс новые блоки из неудачной отправки."""
    quest = db.execute(
        'SELECT * FROM wq_quest WHERE id = ?', (quest_id,)
    ).fetchone()
    if quest is None:
        abort(404)

    riddles = [
        {
            'key': str(row['id']), 'id': row['id'],
            'order': row['riddle_order'], 'image': row['image'],
            'challenges': [],
        }
        for row in db.execute(
            'SELECT * FROM wq_riddle WHERE quest_id = ? '
            'ORDER BY riddle_order',
            (quest_id,),
        )
    ]
    texts = _texts_by_owner(
        db, 'wq_riddle_text', 'riddle_id',
        [r['id'] for r in riddles], RIDDLE_TEXT_FIELDS,
    )
    by_key = {}
    for riddle in riddles:
        riddle['texts'] = texts[riddle['id']]
        by_key[riddle['key']] = riddle

    challenge_rows = db.execute(
        'SELECT * FROM wq_challenge WHERE riddle_id IN '
        '(SELECT id FROM wq_riddle WHERE quest_id = ?) ORDER BY id',
        (quest_id,),
    ).fetchall()
    ctexts = _texts_by_owner(
        db, 'wq_challenge_text', 'challenge_id',
        [c['id'] for c in challenge_rows], CHALLENGE_TEXT_FIELDS,
    )
    for row in challenge_rows:
        by_key[str(row['riddle_id'])]['challenges'].append({
            'key': str(row['id']), 'id': row['id'],
            'riddle_key': str(row['riddle_id']), 'image': row['image'],
            'texts': ctexts[row['id']],
        })

    # После ошибки валидации новые (ещё не сохранённые) блоки возвращаются
    # на страницу с введёнными значениями.
    for key in _form_keys(form, 'r', 'order'):
        if key not in by_key:
            riddle = _blank_riddle(key)
            riddles.append(riddle)
            by_key[key] = riddle
    known = {c['key'] for r in riddles for c in r['challenges']}
    for key in _form_keys(form, 'c', 'riddle'):
        riddle = by_key.get(form.get(f'c-{key}-riddle', ''))
        if key not in known and riddle is not None:
            riddle['challenges'].append(
                _blank_challenge(key, riddle['key'])
            )

    return {
        'quest': quest,
        'quest_texts': _texts_by_owner(
            db, 'wq_quest_text', 'quest_id', [quest_id], QUEST_TEXT_FIELDS
        )[quest_id],
        'city_names': {
            code: ''
            for code in LANGUAGES
        } | {
            row['lang']: row['name']
            for row in db.execute(
                'SELECT lang, name FROM wq_city_text WHERE city_id = ?',
                (quest['city_id'],),
            )
            if row['lang'] in LANGUAGES
        },
        'riddles': riddles,
    }


def _texts_from_form(form, prefix, fields):
    """{язык: {поле: текст}} из полей формы <prefix>-<поле>-<язык>."""
    return {
        code: {
            field: form.get(f'{prefix}-{field}-{code}', '').strip()
            for field in fields
        }
        for code in LANGUAGES
    }


def _require_english(texts, fields, label, errors):
    for field in fields:
        if not texts['en'][field]:
            errors.append(f'{label}: English “{field}” is required.')


def _file_from_form(files, name, label, errors):
    """Загруженное фото (или None); проверяет формат и размер."""
    upload = files.get(name)
    if not upload or not upload.filename:
        return None
    try:
        check_image(upload)
    except ValueError as error:
        errors.append(f'{label}: {error}')
        return None
    return upload


def _parse_edit_form(db, quest, form, files):
    """Прочитать и проверить форму. Возвращает (данные, ошибки)."""
    errors = []
    quest_id = quest['id']
    data = {}

    # --- квест
    data['texts'] = _texts_from_form(form, 'q', QUEST_TEXT_FIELDS)
    _require_english(
        data['texts'], ('title', 'start_point'), 'Quest', errors
    )
    data['city_names'] = {
        code: form.get(f'city-name-{code}', '').strip() for code in LANGUAGES
    }
    if not data['city_names']['en']:
        errors.append('City: the English name is required.')

    data['city_id'] = form.get('q-city_id', type=int)
    if db.execute(
        'SELECT 1 FROM wq_city WHERE id = ?', (data['city_id'],)
    ).fetchone() is None:
        errors.append('Quest: unknown city.')

    data['slug'] = form.get('q-slug', '').strip().lower()
    if not SLUG_RE.fullmatch(data['slug']):
        errors.append(
            'Quest: the slug may contain latin letters, digits and dashes.'
        )
    elif db.execute(
        'SELECT 1 FROM wq_quest WHERE slug = ? AND id != ?',
        (data['slug'], quest_id),
    ).fetchone():
        errors.append(f'Quest: the slug “{data["slug"]}” is already used.')

    data['visibility'] = form.get('q-visibility', '')
    if data['visibility'] not in VISIBILITIES:
        errors.append('Quest: unknown status.')

    data['price'] = _optional_number(form, 'q-price', float, errors)
    data['distance_m'] = _optional_number(form, 'q-distance_m', int, errors)
    data['duration_min'] = _optional_number(
        form, 'q-duration_min', int, errors
    )
    data['image_file'] = _file_from_form(files, 'q-image-file', 'Quest', errors)
    data['image_clear'] = form.get('q-image-clear') == '1'

    # --- загадки
    db_riddle_ids = {
        str(row['id'])
        for row in db.execute(
            'SELECT id FROM wq_riddle WHERE quest_id = ?', (quest_id,)
        )
    }
    db_challenge_ids = {
        str(row['id']): str(row['riddle_id'])
        for row in db.execute(
            'SELECT id, riddle_id FROM wq_challenge WHERE riddle_id IN '
            '(SELECT id FROM wq_riddle WHERE quest_id = ?)',
            (quest_id,),
        )
    }
    data['riddles'] = []
    orders = []
    for key in _form_keys(form, 'r', 'order'):
        if key.isdigit() and key not in db_riddle_ids:
            abort(400)  # чужая загадка
        riddle = {
            'key': key,
            'delete': form.get(f'r-{key}-delete') == '1',
            'texts': _texts_from_form(form, f'r-{key}', RIDDLE_TEXT_FIELDS),
            'image_clear': form.get(f'r-{key}-image-clear') == '1',
        }
        label = f'Riddle {key if key.isdigit() else "(new)"}'
        if not riddle['delete']:
            order = form.get(f'r-{key}-order', '').strip()
            if not order.isdigit() or int(order) < 1:
                errors.append(f'{label}: the order must be 1 or more.')
            else:
                riddle['order'] = int(order)
                orders.append(riddle['order'])
            _require_english(
                riddle['texts'], ('question', 'answers'), label, errors
            )
            riddle['image_file'] = _file_from_form(
                files, f'r-{key}-image-file', label, errors
            )
        data['riddles'].append(riddle)
    if len(orders) != len(set(orders)):
        errors.append('Riddles: every riddle needs its own order number.')

    # --- задания
    alive = {r['key'] for r in data['riddles'] if not r['delete']}
    data['challenges'] = []
    for key in _form_keys(form, 'c', 'riddle'):
        if key.isdigit():
            if key not in db_challenge_ids:
                abort(400)  # чужое задание
            riddle_key = db_challenge_ids[key]
        else:
            riddle_key = form.get(f'c-{key}-riddle', '')
            if riddle_key not in {r['key'] for r in data['riddles']}:
                abort(400)
        challenge = {
            'key': key,
            'riddle_key': riddle_key,
            'delete': form.get(f'c-{key}-delete') == '1'
            or riddle_key not in alive,
            'texts': _texts_from_form(
                form, f'c-{key}', CHALLENGE_TEXT_FIELDS
            ),
            'image_clear': form.get(f'c-{key}-image-clear') == '1',
        }
        if not challenge['delete']:
            label = f'Task {key if key.isdigit() else "(new)"}'
            _require_english(
                challenge['texts'], ('question', 'answers'), label, errors
            )
            challenge['image_file'] = _file_from_form(
                files, f'c-{key}-image-file', label, errors
            )
        data['challenges'].append(challenge)
    return data, errors


def _replace_texts(db, table, key_column, owner_id, texts, fields):
    """Перезаписать строки перевода; язык, где всё пусто, строки не имеет
    (тогда показывается английский)."""
    db.execute(f'DELETE FROM {table} WHERE {key_column} = ?', (owner_id,))
    rows = [
        (
            owner_id, code,
            *(
                values[field] if field in NOT_NULL_FIELDS
                else values[field] or None
                for field in fields
            ),
        )
        for code, values in texts.items()
        if any(values.values())
    ]
    columns = ', '.join((key_column, 'lang') + tuple(fields))
    marks = ', '.join('?' * (len(fields) + 2))
    db.executemany(
        f'INSERT INTO {table} ({columns}) VALUES ({marks})', rows
    )


def _new_image_name(item, stem, current):
    """Новое значение колонки image: загрузка > очистка > без изменений."""
    upload = item.get('image_file')
    if upload:
        return save_image(upload, stem)
    return None if item['image_clear'] else current


def _apply_edit(db, quest, data):
    quest_id = quest['id']
    slug = data['slug']

    # Город: правятся названия города, которому квест принадлежал до
    # сохранения (город общий, поэтому смена города — отдельное поле).
    _replace_texts(
        db, 'wq_city_text', 'city_id', quest['city_id'],
        {code: {'name': name} for code, name in data['city_names'].items()},
        ('name',),
    )

    db.execute(
        'UPDATE wq_quest SET city_id = ?, slug = ?, price = ?, '
        'distance_m = ?, duration_min = ?, image = ?, visibility = ? '
        'WHERE id = ?',
        (
            data['city_id'], slug, data['price'], data['distance_m'],
            data['duration_min'],
            _new_image_name(data, slug, quest['image']),
            data['visibility'], quest_id,
        ),
    )
    _replace_texts(
        db, 'wq_quest_text', 'quest_id', quest_id,
        data['texts'], QUEST_TEXT_FIELDS,
    )

    # Удаление. Каскад в SQLite работает только при PRAGMA foreign_keys,
    # поэтому дочерние строки удаляются явно.
    for challenge in data['challenges']:
        if challenge['delete'] and challenge['key'].isdigit():
            _delete_challenge(db, int(challenge['key']))
    for riddle in data['riddles']:
        if riddle['delete'] and riddle['key'].isdigit():
            for row in db.execute(
                'SELECT id FROM wq_challenge WHERE riddle_id = ?',
                (int(riddle['key']),),
            ).fetchall():
                _delete_challenge(db, row['id'])
            db.execute(
                'DELETE FROM wq_riddle_text WHERE riddle_id = ?',
                (int(riddle['key']),),
            )
            db.execute(
                'DELETE FROM wq_riddle WHERE id = ?', (int(riddle['key']),)
            )

    # Порядок: UNIQUE (quest_id, riddle_order) не даёт поменять два номера
    # местами «в лоб», поэтому сначала номера временно освобождаются.
    db.execute(
        'UPDATE wq_riddle SET riddle_order = -id WHERE quest_id = ?',
        (quest_id,),
    )
    riddle_ids = {}
    for riddle in data['riddles']:
        if riddle['delete']:
            continue
        if riddle['key'].isdigit():
            riddle_id = int(riddle['key'])
            current = db.execute(
                'SELECT image FROM wq_riddle WHERE id = ?', (riddle_id,)
            ).fetchone()['image']
        else:
            riddle_id = db.execute(
                'INSERT INTO wq_riddle (quest_id, riddle_order) '
                'VALUES (?, ?)',
                (quest_id, riddle['order']),
            ).lastrowid
            current = None
        riddle_ids[riddle['key']] = riddle_id
        db.execute(
            'UPDATE wq_riddle SET riddle_order = ?, image = ? WHERE id = ?',
            (
                riddle['order'],
                _new_image_name(riddle, f'{slug}-r{riddle_id}', current),
                riddle_id,
            ),
        )
        _replace_texts(
            db, 'wq_riddle_text', 'riddle_id', riddle_id,
            riddle['texts'], RIDDLE_TEXT_FIELDS,
        )

    for challenge in data['challenges']:
        if challenge['delete']:
            continue
        if challenge['key'].isdigit():
            challenge_id = int(challenge['key'])
            current = db.execute(
                'SELECT image FROM wq_challenge WHERE id = ?', (challenge_id,)
            ).fetchone()['image']
        else:
            challenge_id = db.execute(
                'INSERT INTO wq_challenge (riddle_id) VALUES (?)',
                (riddle_ids[challenge['riddle_key']],),
            ).lastrowid
            current = None
        db.execute(
            'UPDATE wq_challenge SET image = ? WHERE id = ?',
            (
                _new_image_name(challenge, f'{slug}-c{challenge_id}', current),
                challenge_id,
            ),
        )
        _replace_texts(
            db, 'wq_challenge_text', 'challenge_id', challenge_id,
            challenge['texts'], CHALLENGE_TEXT_FIELDS,
        )


def _delete_challenge(db, challenge_id):
    db.execute(
        'DELETE FROM wq_challenge_text WHERE challenge_id = ?',
        (challenge_id,),
    )
    db.execute('DELETE FROM wq_challenge WHERE id = ?', (challenge_id,))


@bp.route('/<int:quest_id>/edit', methods=('GET', 'POST'))
@login_required
def edit(quest_id):
    if not _can_edit():
        abort(403)
    db = get_db()
    quest = db.execute(
        'SELECT * FROM wq_quest WHERE id = ?', (quest_id,)
    ).fetchone()
    if quest is None:
        abort(404)

    if request.method == 'POST':
        data, errors = _parse_edit_form(
            db, quest, request.form, request.files
        )
        if not errors:
            try:
                _apply_edit(db, quest, data)
                db.commit()
            except Exception:
                db.rollback()
                raise
            flash('Saved.')
            return redirect(url_for('quests.edit', quest_id=quest_id))
        for error in errors:
            flash(error)

    return render_template(
        'quests/edit.html',
        cities=_get_cities(db, _language()),
        blank_riddle=_blank_riddle('__KEY__'),
        blank_challenge=_blank_challenge('__KEY__', '__RKEY__'),
        quest_title=_get_quest(db, quest_id, _language())['title'],
        **_edit_model(db, quest_id, request.form),
    )


# ---- отчёт: что отвечают игроки ---------------------------------------------
ANSWER_REPORT_LIMIT = 300


def _answer_rows(db, quest_id, lang, kind, mode):
    """Сгруппированные ответы: один и тот же текст считается один раз."""
    where, params = [], []
    for column, value in (('l.quest_id', quest_id), ('l.lang', lang),
                          ('l.kind', kind)):
        if value:
            where.append(f'{column} = ?')
            params.append(value)
    rows = db.execute(
        'SELECT l.quest_id, l.riddle_id, l.challenge_id, l.kind, l.lang,'
        '       MIN(l.answer) AS answer, COUNT(*) AS times,'
        '       MAX(l.correct) AS was_correct, MAX(l.created) AS last_seen,'
        '       COALESCE(qt.title, q.slug, \'(deleted quest)\') AS quest,'
        '       r.riddle_order,'
        '       COALESCE(ct.question, rt.question, \'(deleted)\') AS question '
        'FROM wq_answer_log l '
        'LEFT JOIN wq_quest q ON q.id = l.quest_id '
        'LEFT JOIN wq_quest_text qt ON qt.quest_id = l.quest_id'
        "                          AND qt.lang = 'en' "
        'LEFT JOIN wq_riddle r ON r.id = l.riddle_id '
        'LEFT JOIN wq_riddle_text rt ON rt.riddle_id = l.riddle_id'
        "                           AND rt.lang = 'en' AND l.kind = 'riddle' "
        'LEFT JOIN wq_challenge_text ct ON ct.challenge_id = l.challenge_id'
        "                              AND ct.lang = 'en' AND l.kind = 'task' "
        + ('WHERE ' + ' AND '.join(where) + ' ' if where else '')
        + 'GROUP BY l.quest_id, l.kind, l.riddle_id, l.challenge_id, l.lang,'
        '         LOWER(l.answer) '
        'ORDER BY times DESC, last_seen DESC LIMIT 5000',
        params,
    ).fetchall()

    accepted_cache, result = {}, []
    for row in rows:
        if row['kind'] == 'task':
            key = ('wq_challenge_text', 'challenge_id', row['challenge_id'])
        else:
            key = ('wq_riddle_text', 'riddle_id', row['riddle_id'])
        if key not in accepted_cache:
            accepted_cache[key] = _get_accepted_answers(db, *key)
        ok_now = is_correct(row['answer'], accepted_cache[key])
        # unresolved — отвечали неверно и до сих пор не принимается:
        # именно эти ответы стоит разобрать на синонимы.
        if mode == 'unresolved' and ok_now:
            continue
        if mode == 'wrong' and row['was_correct']:
            continue
        item = dict(row)
        item['ok_now'] = ok_now
        result.append(item)
    return result


@bp.route('/answers')
@login_required
def answers():
    if not _can_edit():
        abort(403)
    db = get_db()
    quest_id = request.args.get('quest', type=int)
    lang = request.args.get('lang', '')
    kind = request.args.get('kind', '')
    mode = request.args.get('mode', 'unresolved')
    lang = lang if lang in LANGUAGES else ''
    kind = kind if kind in ('riddle', 'task') else ''
    mode = mode if mode in ('unresolved', 'wrong', 'all') else 'unresolved'
    rows = _answer_rows(db, quest_id, lang, kind, mode)

    if request.args.get('format') == 'csv':
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(['quest', 'type', 'riddle_no', 'question', 'lang',
                         'answer', 'times', 'correct_then', 'correct_now',
                         'last_seen'])
        for r in rows:
            answer = r['answer']
            if answer[:1] in ('=', '+', '-', '@'):  # защита от формул Excel
                answer = "'" + answer
            writer.writerow([r['quest'], r['kind'], r['riddle_order'],
                             r['question'], r['lang'], answer, r['times'],
                             r['was_correct'], int(r['ok_now']),
                             r['last_seen']])
        return Response(
            '\ufeff' + out.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition':
                     'attachment; filename=quest-answers.csv'},
        )

    quests = db.execute(
        'SELECT q.id, COALESCE(t.title, q.slug) AS title FROM wq_quest q '
        "LEFT JOIN wq_quest_text t ON t.quest_id = q.id AND t.lang = 'en' "
        'ORDER BY q.id'
    ).fetchall()
    return render_template(
        'quests/answers.html',
        rows=rows[:ANSWER_REPORT_LIMIT],
        total=len(rows),
        limit=ANSWER_REPORT_LIMIT,
        quests=quests,
        f_quest=quest_id, f_lang=lang, f_kind=kind, f_mode=mode,
    )


@bp.post('/<int:quest_id>/delete')
@login_required
def delete(quest_id):
    """Удалить квест вместе с загадками и заданиями.

    Нужно ввести slug квеста: случайное нажатие ничего не удалит.
    Город остаётся (он общий для квестов), файлы фотографий тоже.
    """
    if not _can_edit():
        abort(403)
    db = get_db()
    quest = db.execute(
        'SELECT * FROM wq_quest WHERE id = ?', (quest_id,)
    ).fetchone()
    if quest is None:
        abort(404)
    if request.form.get('confirm_slug', '').strip() != quest['slug']:
        flash('Nothing was deleted: the slug did not match.')
        return redirect(url_for('quests.edit', quest_id=quest_id))

    try:
        # Каскад в SQLite работает только при PRAGMA foreign_keys,
        # поэтому дочерние строки удаляются явно.
        riddle_ids = [
            row['id']
            for row in db.execute(
                'SELECT id FROM wq_riddle WHERE quest_id = ?', (quest_id,)
            )
        ]
        for riddle_id in riddle_ids:
            for row in db.execute(
                'SELECT id FROM wq_challenge WHERE riddle_id = ?',
                (riddle_id,),
            ).fetchall():
                _delete_challenge(db, row['id'])
            db.execute(
                'DELETE FROM wq_riddle_text WHERE riddle_id = ?', (riddle_id,)
            )
        db.execute('DELETE FROM wq_riddle WHERE quest_id = ?', (quest_id,))
        db.execute('DELETE FROM wq_quest_text WHERE quest_id = ?', (quest_id,))
        db.execute('DELETE FROM wq_progress WHERE quest_id = ?', (quest_id,))
        db.execute('DELETE FROM wq_quest WHERE id = ?', (quest_id,))
        db.commit()
    except Exception:
        db.rollback()
        raise
    flash(f'Quest “{quest["slug"]}” deleted.')
    return redirect(url_for('quests.index'))
