-- Схема БД для городских квестов (SQLite).
--
-- Префикс wq_ (walking quest) нужен, чтобы не пересекаться со старыми
-- таблицами quest / quest_task / walking_quest и не ломать уже созданную БД.
--
-- Принципы:
--   * "языконезависимые" данные (цена, длина, порядок) лежат в основной таблице;
--   * все тексты лежат в таблицах *_text, по одной строке на язык
--     (PRIMARY KEY = id объекта + lang);
--   * если строки на нужном языке или конкретного поля нет — приложение
--     показывает английский (lang = 'en') вариант;
--   * загадки (wq_riddle) и дополнительные задания (wq_challenge) — разные
--     таблицы; у загадки может быть несколько заданий, игроку показывается
--     одно, выбранное случайно.

-- Города -------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS wq_city (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS wq_city_text (
  city_id INTEGER NOT NULL REFERENCES wq_city (id) ON DELETE CASCADE,
  lang    TEXT    NOT NULL,
  name    TEXT    NOT NULL,
  PRIMARY KEY (city_id, lang)
);

-- Квесты -------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS wq_quest (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  created      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  city_id      INTEGER NOT NULL REFERENCES wq_city (id) ON DELETE CASCADE,
  slug         TEXT    NOT NULL UNIQUE,
  -- Имя файла фотографии внутри static/img/quests/ (одно фото на квест).
  image        TEXT,
  distance_m   INTEGER,          -- примерная длина маршрута, метры
  duration_min INTEGER,          -- примерное время прохождения, минуты
  -- Цена. NULL или 0 — квест бесплатный; больше 0 — платный.
  price        REAL,
  -- Состояние: 'public' — виден в общем списке; 'private' — в списке его нет,
  -- но он открывается по прямой ссылке; 'in_progress' — в списке есть, но
  -- начать его нельзя (на странице квеста написано, что он в работе).
  visibility   TEXT NOT NULL DEFAULT 'public'
);

CREATE TABLE IF NOT EXISTS wq_quest_text (
  quest_id    INTEGER NOT NULL REFERENCES wq_quest (id) ON DELETE CASCADE,
  lang        TEXT    NOT NULL,
  title       TEXT    NOT NULL,
  description TEXT,              -- краткое описание того, что будет в квесте
  route       TEXT,              -- описание маршрута
  start_point TEXT,              -- точка старта
  PRIMARY KEY (quest_id, lang)
);

-- Загадки ------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS wq_riddle (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  quest_id     INTEGER NOT NULL REFERENCES wq_quest (id) ON DELETE CASCADE,
  -- Порядок загадок в квесте.
  riddle_order INTEGER NOT NULL,
  -- Необязательная фотография (имя файла в static/img/quests/), которая
  -- показывается на экране «Вы ответили правильно».
  image        TEXT,
  UNIQUE (quest_id, riddle_order)
);

CREATE TABLE IF NOT EXISTS wq_riddle_text (
  riddle_id INTEGER NOT NULL REFERENCES wq_riddle (id) ON DELETE CASCADE,
  lang      TEXT    NOT NULL,
  question  TEXT    NOT NULL,
  hint1     TEXT,
  hint2     TEXT,
  hint3     TEXT,
  -- Допустимые ответы через "|" (например: 'cork oak|cork|sobreiro').
  -- Ответ принимается, если совпал с любым вариантом на ЛЮБОМ языке:
  -- игрок может ввести португальское название при русском интерфейсе.
  answers   TEXT    NOT NULL,
  PRIMARY KEY (riddle_id, lang)
);

-- Дополнительные задания после загадок -------------------------------------
CREATE TABLE IF NOT EXISTS wq_challenge (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  riddle_id INTEGER NOT NULL REFERENCES wq_riddle (id) ON DELETE CASCADE,
  -- Необязательная фотография для экрана с интересным фактом.
  image     TEXT
);

CREATE TABLE IF NOT EXISTS wq_challenge_text (
  challenge_id INTEGER NOT NULL REFERENCES wq_challenge (id) ON DELETE CASCADE,
  lang         TEXT    NOT NULL,
  question     TEXT    NOT NULL,
  hint1        TEXT,
  hint2        TEXT,
  hint3        TEXT,
  answers      TEXT    NOT NULL,   -- как в wq_riddle_text
  fact         TEXT,               -- информация, которая показывается после задания
  season       TEXT,               -- оптимальный сезон
  PRIMARY KEY (challenge_id, lang)
);

-- Прогресс вошедших игроков ------------------------------------------------
-- Для игроков без аккаунта то же самое хранится в cookie браузера.
CREATE TABLE IF NOT EXISTS wq_progress (
  user_id  INTEGER NOT NULL REFERENCES user (id) ON DELETE CASCADE,
  quest_id INTEGER NOT NULL REFERENCES wq_quest (id) ON DELETE CASCADE,
  state    TEXT    NOT NULL,       -- JSON состояния игры (см. quests.py)
  updated  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, quest_id)
);

-- Общий счёт игрока по всем квестам.
CREATE TABLE IF NOT EXISTS wq_player (
  user_id INTEGER PRIMARY KEY REFERENCES user (id) ON DELETE CASCADE,
  points  INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_wq_quest_city      ON wq_quest (city_id);
CREATE INDEX IF NOT EXISTS idx_wq_riddle_quest    ON wq_riddle (quest_id, riddle_order);
CREATE INDEX IF NOT EXISTS idx_wq_challenge_riddle ON wq_challenge (riddle_id);

-- Журнал ответов игроков: чтобы видеть, что люди пишут, и пополнять синонимы.
-- Без user_id и без внешних ключей: записи переживают правку и удаление загадок.
CREATE TABLE IF NOT EXISTS wq_answer_log (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  created      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  quest_id     INTEGER NOT NULL,
  riddle_id    INTEGER NOT NULL,
  challenge_id INTEGER,              -- NULL для загадки, id для задания
  kind         TEXT NOT NULL,        -- 'riddle' | 'task'
  lang         TEXT NOT NULL,        -- язык интерфейса игрока
  answer       TEXT NOT NULL,        -- как ввёл игрок (до 200 символов)
  correct      INTEGER NOT NULL,     -- 1, если принят в тот момент
  hints        INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_wq_answer_log_quest
  ON wq_answer_log (quest_id, kind, riddle_id, challenge_id);
