#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file test_text_scoring.py
@brief Text scoring tests
"""

from text_scoring import (
    BusFilter,
    Scorer,
    ScorerBase,
    ScorerKnownPairs,
    ScorerLength,
    ScorerNumDigits,
    ScorerQuestion,
    ScorerRusLetters,
    ScorerTag,
)


def test_bus_travel() -> None:
    """!
    Test bus travel
    @return None
    """
    bus_filter = BusFilter()
    tests = [
        (('#отчет 04.09.26\nМинск-Вильнюс а/п\nEurolines'
          '09:30 выехали вовремя'), True),
        (('09:30 PL\nПрибытие в Варшаву: 12:30 PL'
          'Счастливого пути!\n#отчет #автобус #фаворит'), True),
        (('04.09 07:30 Минск-Вильнюс, Минсктранс.'
          '07:35 - выехали из Минска'), True),
        (('отчет \n04.09 6-30 Минск-Вильнюс. Eurolines'
          '6-30 - выехали из Минска'), True),
        ('Прибытие в Гродно: 09:40\nСчастливого пути!\n#отчет #фаворит', True),
        ('Прохождение 3.09.26\nЭколайнс РБ-РП на 10:10 из Минска', True),
        (('#отчет Минск - Каунас 23:30\n2:00 приехали'
          'на границу\n5:00 автовокзал Вильнюс'), True),
        ('Минск-Варшава \nРичбас \nОтправление из Минска', True)
    ]
    for test in tests:
        is_bus_given = bus_filter.is_bus_travel(test[0])
        is_bus_expected = test[1]
        assert is_bus_given == is_bus_expected


def test_score_rus() -> None:
    """!
    Test score
    @return None
    """
    scorer: ScorerBase = ScorerRusLetters()

    texts_scores = [
        ('Привет, мир! 2026 год; как дела? (Тест: 100%)', 1.0),
        ('', 0.0),
        ('      ', 0.0),
        ('--------', 0.0),
        ('+', 0.0),
        (('27.11 еду Варшава - Брест - Минск, есть '
          '2 места.\nМогу взять документы/передачки. '
          '\nБез предоплаты'), 1.0),
        ('Обратка подвесные', 1.0),
        ('рб-рп, минсктранс, граница 7.5ч', 1.0),
        ('нет', 1.0),
        ('привет', 1.0),
        ('no', 0.0),
        ('good day', 0.0),
        ('22.', 0.0),
        ('#статистика \n#автобус \n#отчет', 1.0),
        ('🧡 [**ORANGE FLEX**](https://flex.orange.pl/)', 0.0),
        ('Какая очередь с бел.литва', 1.0),
    ]

    for test in texts_scores:
        score_given = scorer.get_score(test[0])
        score_expected = test[1]
        assert abs(score_given - score_expected) < 1.0e-8
    # for all tests

    scorer = ScorerLength()
    assert scorer.get_score('') <= 0.1
    assert scorer.get_score('                           ') <= 0.1
    assert scorer.get_score('123456789') <= 0.1
    assert scorer.get_score('1234567890') >= 1.0

    scorer = ScorerNumDigits()
    assert scorer.get_score('') <= 0.1
    assert scorer.get_score('Hello my dear tester. This is 1st attempt') <= 0.1
    assert scorer.get_score('1') <= 0.1
    assert scorer.get_score('11') >= 0.9
    assert scorer.get_score('111') >= 0.9
    assert scorer.get_score('12.5') >= 0.9
    assert scorer.get_score('aaa 12:5 standard protocol.') >= 0.9

    scorer = ScorerTag()
    assert scorer.get_score('') <= 0.1
    assert scorer.get_score('hi how are you? :)') <= 0.1
    s = 'привет как дела?  ----  23n23. #отчет #автобус #фаворит.'
    assert scorer.get_score(s) >= 0.9
    s = '#статистика \n#автобус \n#отчет \n\n25 ноября'
    assert scorer.get_score(s) >= 0.9
    s = '#отчет\nРБ-РП 25.11.26\nИз Минска эколайнс'
    assert scorer.get_score(s) >= 0.9
    s = '#Кузница\n9 авто до шлагбаума'
    assert scorer.get_score(s) >= 0.9
    s = '#статистика. 25.11.2026. Рп-Рб, ричбас '
    assert scorer.get_score(s) >= 0.9
    s = '#eurolines \n**Euro lines 14:20**\n**Минск-Вильнюс'
    assert scorer.get_score(s) >= 0.9

    scorer = ScorerKnownPairs()
    assert scorer.get_score('') <= 0.1

    s = 'Подскажите где посмотреть историю очередей'
    assert scorer.get_score(s) <= -0.9
    s = 'Ищу место Варшава Минск на сегодня 26.11'
    assert scorer.get_score(s) <= -0.9
    s = 'Ищу одно место на раннее утро 27.11 Брест Тересполь'
    assert scorer.get_score(s) <= -0.9
    s = 'Запись в визовые центры Польши в Республике Беларусь'
    assert scorer.get_score(s) <= -0.9
    s = ('СТРАХОВКА ОНЛАЙН **ДЛЯ** **ВЪЕЗДА** '
         '**В** **ЕС\n\n 📗 Зеленая** **карта**')
    assert scorer.get_score(s) <= -0.9
    s = 'Подскажите пожалуйста обстановку РП-РБ'
    assert scorer.get_score(s) <= -0.9
    s = 'Сегодня или завтра может кто едет из Минска'
    assert scorer.get_score(s) <= -0.9
    s = 'Добрый день. Ищу 1 место на завтра вечером из Варшавы в Гродно'
    assert scorer.get_score(s) <= -0.9

    s = '27.11 еду Варшава - Брест - Минск, есть 2 места.'
    assert scorer.get_score(s) >= 0.9
    s = 'при пересечении границы Беларусь-Польша на чужом автомобиле'
    assert scorer.get_score(s) >= 0.9
    s = 'РП-РБ вся граница 45 минут'
    assert scorer.get_score(s) >= 0.9

    s = ('Выезд из Беларуси.\n\nНа графике очередь '
         'в ЗО.\n\n🇱🇻 [ ** Латвия расширила')
    assert scorer.get_score(s) <= 0.1

    s = 'Подскажите что с прохождением границы РБ-ПЛ?'
    assert scorer.get_score(s) >= 0.9

    s = ('РБ - РП. время по РБ. \n9.30 заезд к '
         'белорусам \n12.30 еще на мосту стою.')
    assert scorer.get_score(s) >= 0.9

    s = 'выехали из варшавы интеркарс. границ\n12.00 МИНСК'
    assert scorer.get_score(s) >= 0.9

    s = '12 дня\nГраница заняла 1,5ч'
    assert scorer.get_score(s) >= 0.9
    s = ('Гродно граница РБ прошли РБ контроль  '
         'выехали с РБ, выехали с границы')
    assert scorer.get_score(s) >= 0.9
    s = 'Граница РБ-ЛТ 1час 50мин'
    assert scorer.get_score(s) >= 0.9
    s = 'выезд с пол. границы. итого граница 3ч. в'
    assert scorer.get_score(s) >= 0.9
    s = 'выезд Минск, ~32 чел.\n20.40 граница РБ\n21.40 прошли РБ контроль'
    assert scorer.get_score(s) >= 0.9

    s = ('А что случилось ? Может у кого-то есть '
         'информация почему не работает граница?')
    assert scorer.get_score(s) <= 0.1

    questions = [
        'А что случилось ? ',
        'Подскажите,пожалуйста, \nпри доверенности от владельца?',
        ('Можно ли теперь вернуть залог безналичным способом '
         'на счёт в РФ?'),
        'Подскажите что с прохождением границы РБ-ПЛ?',
        'А доверенность не нужна?',
        ('Доброе утро\nКто-нибудь едет ПЛ-РБ\nНа праздники '
         '24-27-го декабря?'),
        'Подскажите как очередь рп- рб?',
        'из Польши в РБ можно ли привезти колонку JBL 120 ?',
        'границу РП-Беларусь-РП с собакой? \nКакие документы нужны?',
        'Всем доброго утра! Как сейчас обстановка РБ-РП?',
        ('Ищу кто может 28/29/30 ноября '
         'передать посылку 4 кг из Вильнюса в Минск за '
         'вознаграждение?'),
        ('Может кто едет с 28 на 29.11 (до 4:00 ) '
         'Волковыск- Аэропорт Модлин? нужно 1 место'),
    ]
    scorer = ScorerQuestion()
    assert scorer.get_score('') >= 0.0

    for q in questions:
        assert scorer.get_score(q) <= -10.0


def test_total_score() -> None:
    """!
    Test total score on the set of text examples
    @return None
    """
    tests = [
        ('рб-рп, минсктранс, граница 7.5ч', 1.0),
        ('Еду 29.11 с утра Минск Варшава через Брузги. Есть места.', 1.0),
        ('РП-РБ до шлагбаума пусто', 1.0),
        ('Граница каменный заняла 1:20. Очереди на рб стороне не было.', 1.0),
        (('На РБ возможно 0, все упираются в рентген на Латвии, '
          '8 часов у меня заняло прохождение границы'), 1.0),
        ('Подскажите где посмотреть историю очередей', -1.0),
        ('Привет, мир! 2026 год; как дела?', -1.0),
        ('27.11 еду Варшава - Брест - Минск, есть', 1.0),
        ('рб-рп, минсктранс, граница 7.5ч', 1.0),
        ('#статистика \n#автобус \n#отчет', 1.0),
        ('11', -1.0),
    ]
    scorer = Scorer()
    for test in tests:
        score_given = scorer.get_score(test[0])
        score_expected = test[1]
        if score_given != 0.0:
            mult = score_given * score_expected
            assert mult > 0.0001
    # for all test phrases


if __name__ == "__main__":
    test_bus_travel()
    test_score_rus()
    test_total_score()
