"""Тексты интерфейса квестов.

Каждый элемент интерфейса описан ОДИН раз, сразу со всеми переводами:

    'btn_start': {'en': 'Start', 'pt': 'Começar', 'de': 'Starten', ...}

Чтобы добавить язык:
  1. добавьте его в LANGUAGES;
  2. добавьте перевод в каждый ключ UI
     (tests/test_quests_i18n.py подскажет, где перевода не хватает).

Если перевода для выбранного языка нет, показывается английский вариант.
"""

DEFAULT_LANGUAGE = 'en'

LANGUAGES = {
    'en': {'name': 'English', 'flag': '🇬🇧'},
    'pt': {'name': 'Português', 'flag': '🇵🇹'},
    #'de': {'name': 'Deutsch', 'flag': '🇩🇪'},
    #'es': {'name': 'Español', 'flag': '🇪🇸'},
    #'hi': {'name': 'हिन्दी', 'flag': '🇮🇳'},
    'ru': {'name': 'Русский', 'flag': '🇷🇺'},
}

# Языки, в которых десятичный разделитель — запятая.
COMMA_DECIMAL = {'pt', 'de', 'es', 'ru'}

UI = {
    # ---- общее -----------------------------------------------------------
    'page_title': {
        'en': 'City quests',
        'pt': 'Missões da cidade',
        'de': 'Stadt-Quests',
        'es': 'Misiones urbanas',
        'hi': 'शहर के क्वेस्ट',
        'ru': 'Городские квесты',
    },
    'language': {
        'en': 'Language',
        'pt': 'Idioma',
        'de': 'Sprache',
        'es': 'Idioma',
        'hi': 'भाषा',
        'ru': 'Язык',
    },
    'back_to_list': {
        'en': 'Back to the quest list',
        'pt': 'Voltar à lista de missões',
        'de': 'Zur Quest-Liste',
        'es': 'Volver a la lista de misiones',
        'hi': 'क्वेस्ट सूची पर वापस',
        'ru': 'К списку квестов',
    },

    # ---- список квестов --------------------------------------------------
    'intro': {
        'en': 'Choose your next little adventure.',
        'pt': 'Escolha a sua próxima pequena aventura.',
        'de': 'Wähle dein nächstes kleines Abenteuer.',
        'es': 'Elige tu próxima pequeña aventura.',
        'hi': 'अपना अगला छोटा-सा रोमांच चुनिए।',
        'ru': 'Выберите своё следующее маленькое приключение.',
    },
    'city': {
        'en': 'City',
        'pt': 'Cidade',
        'de': 'Stadt',
        'es': 'Ciudad',
        'hi': 'शहर',
        'ru': 'Город',
    },
    'all_cities': {
        'en': 'All cities',
        'pt': 'Todas as cidades',
        'de': 'Alle Städte',
        'es': 'Todas las ciudades',
        'hi': 'सभी शहर',
        'ru': 'Все города',
    },
    'no_quests': {
        'en': 'No quests in this city yet.',
        'pt': 'Ainda não há missões nesta cidade.',
        'de': 'In dieser Stadt gibt es noch keine Quests.',
        'es': 'Aún no hay misiones en esta ciudad.',
        'hi': 'इस शहर में अभी कोई क्वेस्ट नहीं है।',
        'ru': 'В этом городе пока нет квестов.',
    },
    'free': {
        'en': 'Free',
        'pt': 'Grátis',
        'de': 'Kostenlos',
        'es': 'Gratis',
        'hi': 'निःशुल्क',
        'ru': 'Бесплатно',
    },
    'status_done': {
        'en': 'Completed',
        'pt': 'Concluída',
        'de': 'Abgeschlossen',
        'es': 'Completada',
        'hi': 'पूरा हुआ',
        'ru': 'Пройден',
    },
    'status_progress': {
        'en': 'In progress',
        'pt': 'Em curso',
        'de': 'Läuft',
        'es': 'En curso',
        'hi': 'जारी है',
        'ru': 'В процессе',
    },
    'status_soon': {
        'en': 'Coming soon',
        'pt': 'Brevemente',
        'de': 'Demnächst',
        'es': 'Próximamente',
        'hi': 'जल्द आ रहा है',
        'ru': 'Скоро',
    },
        'status_in_work': {
        'en': 'Under development',
        'pt': 'Em desenvolvimento',
        'de': 'In Arbeit',
        'es': 'En desarrollo',
        'hi': 'विकास जारी है',
        'ru': 'В работе',
    },

    # ---- страница квеста -------------------------------------------------
    'route': {
        'en': 'The route',
        'pt': 'O percurso',
        'de': 'Die Route',
        'es': 'El recorrido',
        'hi': 'मार्ग',
        'ru': 'Описание маршрута',
    },
    'start_point': {
        'en': 'Start point',
        'pt': 'Ponto de partida',
        'de': 'Startpunkt',
        'es': 'Punto de partida',
        'hi': 'प्रारंभ बिंदु',
        'ru': 'Точка старта',
    },
    'distance': {
        'en': 'Approx. length',
        'pt': 'Extensão aproximada',
        'de': 'Ungefähre Länge',
        'es': 'Longitud aproximada',
        'hi': 'लगभग दूरी',
        'ru': 'Примерная длина',
    },
    'duration': {
        'en': 'Approx. time',
        'pt': 'Duração aproximada',
        'de': 'Ungefähre Dauer',
        'es': 'Duración aproximada',
        'hi': 'लगभग समय',
        'ru': 'Примерное время',
    },
    'stops': {
        'en': 'Stops on the route',
        'pt': 'Paragens no percurso',
        'de': 'Stationen auf der Route',
        'es': 'Paradas en la ruta',
        'hi': 'मार्ग में पड़ाव',
        'ru': 'Пунктов на маршруте',
    },
    'btn_start': {
        'en': 'Start',
        'pt': 'Começar',
        'de': 'Starten',
        'es': 'Empezar',
        'hi': 'शुरू करें',
        'ru': 'Начать',
    },
    'btn_continue': {
        'en': 'Continue',
        'pt': 'Continuar',
        'de': 'Fortsetzen',
        'es': 'Continuar',
        'hi': 'जारी रखें',
        'ru': 'Продолжить',
    },
    'btn_again': {
        'en': 'Play again',
        'pt': 'Jogar novamente',
        'de': 'Nochmal spielen',
        'es': 'Jugar de nuevo',
        'hi': 'फिर से खेलें',
        'ru': 'Пройти снова',
    },
    'btn_pay': {
        'en': 'Pay',
        'pt': 'Pagar',
        'de': 'Bezahlen',
        'es': 'Pagar',
        'hi': 'भुगतान करें',
        'ru': 'Оплатить',
    },
    'quest_done_status': {
        'en': 'You have already completed this quest',
        'pt': 'Já concluiu esta missão',
        'de': 'Du hast diese Quest bereits abgeschlossen',
        'es': 'Ya has completado esta misión',
        'hi': 'आप यह क्वेस्ट पहले ही पूरा कर चुके हैं',
        'ru': 'Этот квест уже пройден',
    },

    # ---- игра ------------------------------------------------------------
    'riddle': {
        'en': 'Riddle',
        'pt': 'Enigma',
        'de': 'Rätsel',
        'es': 'Acertijo',
        'hi': 'पहेली',
        'ru': 'Загадка',
    },
    'task': {
        'en': 'Task',
        'pt': 'Tarefa',
        'de': 'Aufgabe',
        'es': 'Tarea',
        'hi': 'कार्य',
        'ru': 'Задание',
    },
    'fact': {
        'en': 'Interesting fact',
        'pt': 'Curiosidade',
        'de': 'Wissenswertes',
        'es': 'Dato curioso',
        'hi': 'रोचक तथ्य',
        'ru': 'Интересный факт',
    },
    'season': {
        'en': 'Best season',
        'pt': 'Melhor época',
        'de': 'Beste Jahreszeit',
        'es': 'Mejor temporada',
        'hi': 'सर्वश्रेष्ठ मौसम',
        'ru': 'Оптимальный сезон',
    },
    'hints': {
        'en': 'Hints',
        'pt': 'Pistas',
        'de': 'Tipps',
        'es': 'Pistas',
        'hi': 'संकेत',
        'ru': 'Подсказки',
    },
    'hint_n': {
        'en': 'Hint {n}',
        'pt': 'Pista {n}',
        'de': 'Tipp {n}',
        'es': 'Pista {n}',
        'hi': 'संकेत {n}',
        'ru': 'Подсказка {n}',
    },
    'hint_open': {
        'en': 'Open hint {n}',
        'pt': 'Abrir a pista {n}',
        'de': 'Tipp {n} öffnen',
        'es': 'Abrir la pista {n}',
        'hi': 'संकेत {n} खोलें',
        'ru': 'Открыть подсказку {n}',
    },
    'answer': {
        'en': 'Answer',
        'pt': 'Resposta',
        'de': 'Antwort',
        'es': 'Respuesta',
        'hi': 'उत्तर',
        'ru': 'Ответ',
    },
    'check_answer': {
        'en': 'Check answer',
        'pt': 'Verificar resposta',
        'de': 'Antwort prüfen',
        'es': 'Comprobar respuesta',
        'hi': 'उत्तर जाँचें',
        'ru': 'Проверить ответ',
    },
    'wrong': {
        'en': 'Not quite. Try again or open a hint.',
        'pt': 'Ainda não. Tente outra vez ou abra uma pista.',
        'de': 'Leider falsch. Versuche es noch einmal oder öffne einen Tipp.',
        'es': 'Todavía no. Inténtalo de nuevo o abre una pista.',
        'hi': 'अभी सही नहीं है। फिर कोशिश कीजिए या कोई संकेत खोलिए।',
        'ru': 'Пока неверно. Попробуйте ещё раз или откройте подсказку.',
    },
    'correct': {
        'en': 'Hooray! Correct answer!',
        'pt': 'Boa! Resposta certa!',
        'de': 'Hurra! Richtige Antwort!',
        'es': '¡Hurra! ¡Respuesta correcta!',
        'hi': 'शाबाश! सही उत्तर!',
        'ru': 'Ура! Вы ответили правильно!',
    },
    'next': {
        'en': 'Next',
        'pt': 'Seguinte',
        'de': 'Weiter',
        'es': 'Siguiente',
        'hi': 'आगे',
        'ru': 'Далее',
    },

    # ---- финал -----------------------------------------------------------
    'finish_title': {
        'en': 'Quest complete!',
        'pt': 'Missão concluída!',
        'de': 'Quest geschafft!',
        'es': '¡Misión completada!',
        'hi': 'क्वेस्ट पूरा हुआ!',
        'ru': 'Квест пройден!',
    },
    'finish_text': {
        'en': 'Congratulations! You have explored every stop.',
        'pt': 'Parabéns! Explorou todas as paragens.',
        'de': 'Glückwunsch! Du hast alle Stationen erkundet.',
        'es': '¡Enhorabuena! Has explorado todas las paradas.',
        'hi': 'बधाई हो! आपने सभी पड़ाव घूम लिए।',
        'ru': 'Поздравляем! Вы прошли все пункты маршрута.',
    },
    'play_fanfare': {
        'en': 'Play the fanfare',
        'pt': 'Tocar a fanfarra',
        'de': 'Fanfare abspielen',
        'es': 'Reproducir la fanfarria',
        'hi': 'विजय-धुन बजाएँ',
        'ru': 'Включить фанфары',
    },

    # ---- баллы и регистрация --------------------------------------------
    'points': {
        'en': 'Points',
        'pt': 'Pontos',
        'de': 'Punkte',
        'es': 'Puntos',
        'hi': 'अंक',
        'ru': 'Очки',
    },
    'points_total': {
        'en': 'Your points',
        'pt': 'Os seus pontos',
        'de': 'Deine Punkte',
        'es': 'Tus puntos',
        'hi': 'आपके अंक',
        'ru': 'Ваши очки',
    },
    'points_earned': {
        'en': 'You earned {n} out of {max} points.',
        'pt': 'Ganhou {n} de {max} pontos.',
        'de': 'Du hast {n} von {max} Punkten erhalten.',
        'es': 'Has ganado {n} de {max} puntos.',
        'hi': 'आपने {max} में से {n} अंक कमाए।',
        'ru': 'Вы заработали {n} из {max} баллов.',
    },
    'hint_cost': {
        'en': 'Each hint costs {cost} points.',
        'pt': 'Cada pista custa {cost} pontos.',
        'de': 'Jeder Tipp kostet {cost} Punkte.',
        'es': 'Cada pista cuesta {cost} puntos.',
        'hi': 'हर संकेत के लिए {cost} अंक कटते हैं।',
        'ru': 'Каждая подсказка стоит {cost} баллов.',
    },
    'finish_score': {
        'en': 'Your score for this quest: {n} out of {max} points.',
        'pt': 'A sua pontuação nesta missão: {n} de {max} pontos.',
        'de': 'Dein Ergebnis in dieser Quest: {n} von {max} Punkten.',
        'es': 'Tu puntuación en esta misión: {n} de {max} puntos.',
        'hi': 'इस क्वेस्ट में आपके अंक: {max} में से {n}।',
        'ru': 'Ваш результат в этом квесте: {n} из {max} баллов.',
    },
    'sync_title': {
        'en': 'Sync your progress between devices',
        'pt': 'Sincronize o progresso entre dispositivos',
        'de': 'Fortschritt zwischen Geräten synchronisieren',
        'es': 'Sincroniza tu progreso entre dispositivos',
        'hi': 'उपकरणों के बीच प्रगति सिंक करें',
        'ru': 'Синхронизация между устройствами',
    },
    'sync_text': {
        'en': 'Register or log in to keep your progress and points on all your devices. You can also play without registering — the game is available to everyone.',
        'pt': 'Registe-se ou inicie sessão para guardar o seu progresso e pontos em todos os dispositivos. Também pode jogar sem se registar — o jogo está disponível para todos.',
        'de': 'Registriere dich oder melde dich an, um deinen Fortschritt und deine Punkte auf allen Geräten zu behalten. Du kannst auch ohne Registrierung spielen — das Spiel steht allen offen.',
        'es': 'Regístrate o inicia sesión para conservar tu progreso y tus puntos en todos tus dispositivos. También puedes jugar sin registrarte: el juego está abierto para todos.',
        'hi': 'अपने सभी उपकरणों पर प्रगति और अंक सहेजने के लिए रजिस्टर करें या लॉग इन करें। रजिस्टर किए बिना भी आप खेल सकते हैं — खेल सभी के लिए उपलब्ध है।',
        'ru': 'Зарегистрируйтесь или войдите, чтобы прогресс и баллы синхронизировались между вашими устройствами. Можно играть и без регистрации — игра доступна всем.',
    },
    'btn_register': {
        'en': 'Register',
        'pt': 'Registar',
        'de': 'Registrieren',
        'es': 'Registrarse',
        'hi': 'रजिस्टर करें',
        'ru': 'Зарегистрироваться',
    },
    'btn_login': {
        'en': 'Log in',
        'pt': 'Iniciar sessão',
        'de': 'Anmelden',
        'es': 'Iniciar sesión',
        'hi': 'लॉग इन करें',
        'ru': 'Войти',
    },
    'saved_to_account': {
        'en': 'Your progress is saved to your account.',
        'pt': 'O seu progresso é guardado na sua conta.',
        'de': 'Dein Fortschritt wird in deinem Konto gespeichert.',
        'es': 'Tu progreso se guarda en tu cuenta.',
        'hi': 'आपकी प्रगति आपके खाते में सहेजी जाती है।',
        'ru': 'Ваш прогресс сохраняется в вашем аккаунте.',
    },

    # ---- единицы измерения ----------------------------------------------
    'unit_m': {
        'en': 'm', 'pt': 'm', 'de': 'm', 'es': 'm', 'hi': 'मी', 'ru': 'м',
    },
    'unit_km': {
        'en': 'km', 'pt': 'km', 'de': 'km', 'es': 'km', 'hi': 'किमी',
        'ru': 'км',
    },
    'unit_min': {
        'en': 'min', 'pt': 'min', 'de': 'Min.', 'es': 'min', 'hi': 'मिनट',
        'ru': 'мин',
    },
    'unit_h': {
        'en': 'h', 'pt': 'h', 'de': 'Std.', 'es': 'h', 'hi': 'घंटे',
        'ru': 'ч',
    },
}


def translate(key, lang, **params):
    """Текст интерфейса для ключа `key` на языке `lang` (иначе — на en).

    Неизвестный ключ — это опечатка в шаблоне, поэтому он намеренно
    вызывает KeyError, а не молча показывает пустую строку.
    """
    translations = UI[key]
    text = translations.get(lang) or translations[DEFAULT_LANGUAGE]
    return text.format(**params) if params else text
