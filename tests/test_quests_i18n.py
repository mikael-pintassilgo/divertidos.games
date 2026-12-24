"""Проверки данных квестов, которым не нужен Flask.

Запуск из корня проекта:  pytest tests/test_quests_i18n.py
"""
from flaskr import quests_seed
from flaskr.quests_answers import is_correct, normalize, split_answers
from flaskr.quests_i18n import DEFAULT_LANGUAGE, LANGUAGES, UI, translate


def test_every_ui_text_has_every_language():
    missing = [
        f'{key}: {code}'
        for key, translations in UI.items()
        for code in LANGUAGES
        if not translations.get(code)
    ]
    assert not missing, f'Нет переводов: {missing}'


def test_ui_has_no_unknown_languages():
    unknown = {
        code for translations in UI.values() for code in translations
    } - set(LANGUAGES)
    assert not unknown


def test_hint_placeholders_are_kept_in_all_languages():
    for key in ('hint_n', 'hint_open'):
        for code in LANGUAGES:
            assert '{n}' in UI[key][code], (key, code)


def test_placeholders_match_english_in_all_languages():
    import string
    def names(text):
        return {f for _, f, _, _ in string.Formatter().parse(text) if f}
    for key, translations in UI.items():
        for code in LANGUAGES:
            assert names(translations[code]) == names(translations['en']), (
                key, code
            )


def test_translate_falls_back_to_english():
    assert translate('btn_start', 'xx') == UI['btn_start'][DEFAULT_LANGUAGE]
    assert translate('hint_n', 'ru', n=2) == 'Подсказка 2'


def test_seed_texts_exist_for_every_language():
    def check(items, fields):
        for item in items:
            for field in fields:
                assert set(item[field]) == set(LANGUAGES), (
                    item.get('slug') or item['id'], field
                )

    check(quests_seed.CITIES, ['name'])
    check(
        quests_seed.QUESTS,
        ['title', 'description', 'route', 'start_point'],
    )
    check(
        quests_seed.RIDDLES,
        ['question', 'hint1', 'hint2', 'hint3', 'answers'],
    )
    check(
        quests_seed.CHALLENGES,
        ['question', 'hint1', 'hint2', 'hint3', 'answers', 'fact', 'season'],
    )


def test_seed_links_follow_the_task_tables():
    riddles = {r['id']: r for r in quests_seed.RIDDLES}
    assert [r['id'] for r in sorted(
        riddles.values(), key=lambda r: r['order']
    )] == [1, 3, 2]
    for challenge in quests_seed.CHALLENGES:
        assert challenge['riddle_id'] in riddles


def test_every_hint3_of_a_riddle_is_accepted_somewhere():
    """Все допустимые ответы нормализуются в непустую строку."""
    for item in quests_seed.RIDDLES + quests_seed.CHALLENGES:
        for code, answers in item['answers'].items():
            assert split_answers(answers), (item['id'], code)
            assert all(normalize(a) for a in split_answers(answers))


def test_answer_matching():
    cork = ['cork oak', 'sobreiro']
    assert is_correct('Sobreiro', cork)
    assert is_correct('  the CORK oak! ', cork)
    assert not is_correct('oak', cork)
    assert not is_correct('', cork)
    assert is_correct('Жёлудь', ['желудь'])
    assert is_correct('polinizacao', ['polinização'])
    assert is_correct('परागण', ['परागण'])
    assert is_correct('2', ['2', 'two'])
    assert not is_correct('12', ['2'])
