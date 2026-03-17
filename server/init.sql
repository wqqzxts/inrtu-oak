CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analyses (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    conclusion TEXT NOT NULL,
    wbc NUMERIC(10,3),
    rbc NUMERIC(10,3),
    hgb NUMERIC(10,3),
    hct NUMERIC(10,3),
    mcv NUMERIC(10,3),
    mch NUMERIC(10,3),
    mchc NUMERIC(10,3),
    rdw_cv NUMERIC(10,3),
    rdw_sd NUMERIC(10,3),
    plt NUMERIC(10,3),
    mpv NUMERIC(10,3),
    pdw NUMERIC(10,3),
    pct NUMERIC(10,3),
    neu NUMERIC(10,3),
    leu NUMERIC(10,3),
    mon NUMERIC(10,3),
    eos NUMERIC(10,3),
    bas NUMERIC(10,3)
);

CREATE TABLE IF NOT EXISTS reference_norms (
    id SERIAL PRIMARY KEY,
    code VARCHAR(16) UNIQUE NOT NULL,
    name VARCHAR(128) NOT NULL,
    unit VARCHAR(32) NOT NULL,
    min_value NUMERIC(10,3) NOT NULL,
    max_value NUMERIC(10,3) NOT NULL
);

INSERT INTO reference_norms (code, name, unit, min_value, max_value) VALUES
('WBC',    'Лейкоциты',                                                    '10^9/л',  4.0,   9.0),
('RBC',    'Эритроциты',                                                   '10^12/л', 3.8,   5.5),
('HGB',    'Гемоглобин',                                                   'г/л',     120.0, 160.0),
('HCT',    'Гематокрит',                                                   '%',       36.0,  48.0),
('MCV',    'Средний объём эритроцита',                                     'фл',      80.0,  100.0),
('MCH',    'Среднее содержание гемоглобина в эритроците',                  'пг',      26.0,  34.0),
('MCHC',   'Средняя концентрация гемоглобина в эритроците',               'г/л',     320.0, 360.0),
('RDW_CV', 'Коэффициент вариации ширины распределения эритроцитов',       '%',       11.5,  14.5),
('RDW_SD', 'Стандартное отклонение ширины распределения эритроцитов',     'фл',      37.0,  54.0),
('PLT',    'Тромбоциты',                                                   '10^9/л',  150.0, 400.0),
('MPV',    'Средний объём тромбоцита',                                     'фл',      7.5,   12.5),
('PDW',    'Разброс тромбоцитов по размеру',                              '%',       10.0,  20.0),
('PCT',    'Тромбокрит',                                                   '%',       0.1,   0.5),
('NEU',    'Нейтрофилы',                                                   '%',       45.0,  75.0),
('LEU',    'Лимфоциты',                                                    '%',       18.0,  40.0),
('MON',    'Моноциты',                                                     '%',       2.0,   9.0),
('EOS',    'Эозинофилы',                                                   '%',       0.5,   5.0),
('BAS',    'Базофилы',                                                     '%',       0.0,   1.0)
ON CONFLICT (code) DO NOTHING;
