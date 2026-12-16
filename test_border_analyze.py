#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file test_border_analyze.py
@brief Test border extract functionality with individual posts
"""

import asyncio
from dataclasses import dataclass

import numpy as np
import ollama

from border_analyze import (
    calculate_duration,
    extract_border_cross_for_document,
    extract_explicit_minutes,
)
from border_result import Direction
from post import Post


def test_time_delta() -> None:
    """!
    Test minute difference between two times
    @return None
    """

    #
    # Test structure:
    # [0]: start time
    # [1]: end time
    # [2]: start time zone
    # [3]: end time zone
    # [4]: date
    # [5]: expected delta time in minutes
    tests = [
        ('09:00', '10:00', 'Europe/Warsaw', 'Europe/Warsaw',
         '2025-12-01', 60),
        ('09:00', '10:00', 'same', 'same', '2025-12-01', 60),
        ('09:00', '10:00', '', '', '2025-12-01', 60),
        ('23:00', '02:00', 'same', 'same', '2025-12-01', 180),
        ('09:00', '10:00', 'Europe/Vilnius', 'Europe/Minsk',
         '2025-12-01', 0),
        ('09:00', '11:00', 'Europe/Vilnius', 'Europe/Minsk',
         '2025-12-01', 60),
        ('09:00', '10:00', 'Europe/Minsk', 'Europe/Vilnius',
         '2025-12-01', 120),
        ('09:00', '10:00', 'Europe/Toksovo', 'Europe/Syargi',
         '2025-12-01', None),
        ('09:00', '10:30', 'Europe/Vilnius', 'Europe/Minsk',
         '2025-12-01', 30),
    ]

    for test in tests:
        dif_given = calculate_duration(
            test[0], test[1], test[2], test[3], test[4])
        dif_expected = test[5]
        assert dif_given == dif_expected
    # for all tests


@dataclass
class TestDescription:
    """Single test"""

    ## post text
    text: str

    ## border cross direction
    direction: Direction

    ## expected duration
    explicit_minutes: int | None = None

    ## border cross calculated duration
    calculate_duration: int | None = None


def test_border_cross_time() -> None:
    """!
    Test border start and stop time
    @return None
    """
    e = np.zeros(2)
    id_doc = 2131012
    date_doc = '2026-11-26T07:01:00+00:00'

    tests: list[TestDescription] = [
        TestDescription(
            text="""
            23.11 Минсктранс**.
            **Варшава - Минск **.
            22:40 (00:40) Отправление из Белостока.
            23:30 (01:30) Приехали на границу.
            23:46 (01:46) Контроль PL.
            00:07 (02:07) Прошли контроль PL. Избирательно проверили
            1 сумку из багажника.
            00:15 (02:15) Дьюти фри.
            00:55 (02:55) Контроль РБ.
            01:38 (03:38) Прошли контроль РБ, ждём людей с беседы.
            03:36 (05:36) Выезжаем с границы.
            """,
            direction="PL-BY",
            # 23:30(PL) - 03:36(PL): 3h + 30 + 36 = 180 + 66 = 246
            explicit_minutes=0,
            calculate_duration=246
        ),
        TestDescription(
            text="""
            Маршрут: Гродно – Белосток - Варшава аэропорт им.Шопена.
            Отправление из Гродно: 01:00 24.11.2026г.:
            Прибытие на границу BY: 02:00 BY
            Выезд с границы PL: 02:30 PL (04:30 BY)
            Прибытие в Белосток: 03:30 PL
            Прибытие в Варшаву: 06:30 PL
            Счастливого пути!
            """,
            direction="BY-PL",
            # 02:00(BY) - 02:30(PL)=04:30(BY): 2h 30 min = 120+30 = 150
            explicit_minutes=0,
            calculate_duration=150
        ),
        TestDescription(
            text="""
            Эколайнс Беларусь - Литва
            0.20 выехали с автовокзала в Минске
            2.00 приехали к белорусам
            3.10 подъехали к шлагбауму ЛТ
            4.10 зашли на контроль
            4.40 вышли
            5.55 выехали , так как ждали водителей все это время
            Опоздали на самолет, спасибо!
            """,
            direction="BY-LT",
            # 02:00(BY) - 04:40(BY): 2h 40min = 120+40 = 160
            explicit_minutes=0,
            calculate_duration=160
        ),
        TestDescription(
            text="""
            РБ->РП
            Автобус Минск-Гданьск 20.06
            Время белорусское:
            20:00 приехали к границе
            6:00 заехали за шлагбаум к белорусам
            9:30 прошли бел контроль
            10:00 подъехали к полякам
            11:00 выехали с границы
            """,
            direction="BY-PL",
            # 20:00(BY) - 11:00(BY): 15h = 900
            explicit_minutes=0,
            calculate_duration=900
        ),
        TestDescription(
            text="""
            отчет РП-РБ Визит тур, время везде польское
            18:55 отправление из Варшавы
            22:00 прибытие на границу РП
            23:05 запустили за шлагбаум, перед нами 3 автобуса
            00:15 пригласили на паспортный
            00:45 выехали на мост
            01:30 заехали за шлагбаум РБ
            02:25 запустили на паспортный
            05:00 отъехали от границы РБ
            сам паспортный прошли меньше чем за час, все остальное
            время ждали пассажира и так
            и не дождались, какие-то проблемы с документами у него были
            """,
            direction="PL-BY",
            # 22:00(PL) - 05:00(PL): 7h = 420
            explicit_minutes=0,
            calculate_duration=420
        ),
        TestDescription(
            text="""
            отчет РП-РБ 19.07
            17:00 Варшава-Минск (HERMEK), маршрут из Познани.
            Все по польскому времени.
            В 19:30 были 6-м автобусом до шлагбаума.
            Простояли 2.5 ч до заезда к полякам (в 22:00 заехали)
            В 23:00 стали перед шлагбаумом РБ
            3:00 выехали после контроля РБ
            Польский контроль - 1 час\nБелорусский контроль - 4 часа
            Общее ожидание 7.5 часов\n\nЛегкого прохождения границы!
            """,
            direction="PL-BY",
            # 22:00(PL) - 03:00(PL): 5h = 300
            explicit_minutes=0,
            calculate_duration=300
        ),
        TestDescription(
            text="""
            9.30 регистрация в ЗО 9-e.
            10.00 вызов из ЗО
            10.20 приехал на границу
            10.21 прошел паспортный
            10.27 въезд из РБ на ПП РП
            10.49 прошел паспортный РП
            11.26 Польша.
            Таможня на забитом. Нашюзад очереди нет
            """,
            direction="BY-PL",
            # 09:30(BY) - 10:49(PL)=12:49(BY): 2h + 30 + 49 = 120 + 79 = 199
            explicit_minutes=0,
            calculate_duration=199
        ),
        TestDescription(
            text="""
            Автобус Минсктранс
            17:00 отправился из аэропорта «Шопена» по расписанию
            19:35 прибыли на границу. Первые перед шлагбаумом
            20:10 под шлагбаум - перед нами 2 автобуса
            21:00 прошли польскую границу
            21:10 подъехали к белорусам
            Время польское
            Очень долго просто стояли во дворе
            В 03:00 выехали с границы
            В 08:00 в Минске
            """,
            direction="PL-BY",
            # 19:35(PL) - 03:00(PL): 7h + 25 min = 420 + 25 = 445
            explicit_minutes=0,
            calculate_duration=445
        ),
        TestDescription(
            text="""
                Toks\nRB-LT. 20.00 выезд из Минска
                22.10 заехали под первый шлагбаум
                22.43 въехали на контроль Литвы ( перед нами два автобуса)
                00.15 въехали в Литву, едем в аэропорт
                """,
            direction="BY-LT",
            explicit_minutes=0,
            # 22:10 - 00:15: 50 + 60 + 15 = 125
            calculate_duration=125
        ),
        TestDescription(
            text="""
            РП-РБ 05.11.
            Варшава -Минск 17:30 Зеленый коридор,Время белорусское)
            21:23 заехали  в ЗО
            21:38 заехали к полякам
            22:46 выехали от поляков
            22:50 заехали к белорусам
            00:55 выехали от белорусов
            """,
            direction="PL-BY",
            # 21:23(BY) - 00:55(BY): 2h + 37 + 55 = 120 + 92 = 212
            explicit_minutes=0,
            calculate_duration=212
        ),
        TestDescription(
            text="""
            #статистика РБ-РП 24.11. Автобус визит тур Минск-Краков
            20:00 выезд из Минска
            01:30 подъехали к границе РБ. Стали в очередь пятыми
            06:00 прошли РБ
            9:00 проходим РП
            """,
            direction="BY-PL",
            # 01:30(BY) - 09:00(BY): 7h + 30 = 420 + 30 = 450
            explicit_minutes=0,
            calculate_duration=450
        ),
        TestDescription(
            text="""
            РП-РБ время белорусское
            21:45 были в очереди двадцатыми
            22:30 запустили поляки, смотрят выборочно
            3:35 выехали с красного канала с декларированием духового шкафа
            """,
            direction="BY-PL",
            # possible improvement: no entry / exit events detected
            # 21:45(BY) - 03:35(BY): 5h + 15 + 35 = 300 + 50 = 350
            explicit_minutes=0,
            calculate_duration=350
        ),
        TestDescription(
            text="""
            РП-РБ:
            16:20 стали в очередь к Полякам 24-ые;
            18:45 подъехали к бел шлагбауму;
            19:05 уехали от наших, досмотри поверхностный,
            время польское
            """,
            direction="PL-BY",
            # 16:20(PL) - 19:05(PL)): 3h - 20 + 5
            explicit_minutes=0,
            calculate_duration=3 * 60 - 15
        ),

        TestDescription(
            text="""
            автобус Latlines  Гомель-Рига, выезд 7.01.
            Заехали на границу в 1ч ночи (уже 8янв получается)),
            прошли обе стороны в 3.10 примерно.
            На рб стороне проверили.
            """,
            direction="BY-LV",
            explicit_minutes=0,
            calculate_duration=2 * 60 + 10,
        ),
        TestDescription(
            text="""
            отчет\n07.01- Эколайнс
            11:15 аэропорт Вильнюс (время литовское)
            17:05 Минск, вокзал (время бел)
            Первый раз билеты покупала у водителя. На сайте 80 евро,
            водитель взял 60)",
            """,
            direction="LT-BY",
            explicit_minutes=0,
            calculate_duration=0
        ),
        TestDescription(
            text="""
            Отчет 07.01.2026.\n8.05-Минск-Мариямполь!
            Время РБ!\n11.35-Граница РБ-сразу на \nпаспортный!!
            12.40-Паспортный прошли РБ.
            12.45-Заехали на LT.
            13.25-Прошли LT.Паспортный и таможню! Все по праздничному
            """,
            direction="BY-LT",
            explicit_minutes=0,
            # 11:35 - 13:25: 2h - 10
            calculate_duration=2 * 60 - 10
        ),
        TestDescription(
            text="""
            отчет Варшава-Минск 07.01
            Минсктранс (время везде польское)
            07.00 - выезд из Варшавы по расписанию
            10.04 - шлагбаум РП
            10.34 - шлагбаум РБ
            11.45 - обе границы пройдены
            """,
            direction="PL-BY",
            explicit_minutes=0,
            # 10:04 - 11:45: 1h - 4 + 45 = 101
            calculate_duration=101
        ),
        TestDescription(
            text="""
            #отчет**** Минск — Варшава (Минсктранс, 07.01) время по Беларуси**
            08:00 выезд из Минска
            10:15 Барановичи (еще заезжали в Слоним, Зельву и Волковыск)
            12:40 приехали на границу
            14:10 прошли белорусов
            17:00 прошли поляков, выезжаем
            """,
            direction="BY-PL",
            explicit_minutes=0,
            # 12:40 - 17:00: 4h + 20
            calculate_duration=4 * 60 + 20
        ),
        TestDescription(
            text="""
            РП-РБ.
            Белосток-Гродно Gaja.
            18.25 выезд из Белостока.
            19.15 заехали на границу РП.
            19.55 прошли РП.
            20.00 заехали в РБ.
            20.35 позвали на контроль РБ.
            22.00 выехали с границы (1 час ждали человека с беседы).
            Время польское
            """,
            direction="PL-BY",
            # 19:15(PL) - 22:00(PL)): 3h - 15
            explicit_minutes=0,
            calculate_duration=3 * 60 - 15
        ),
        TestDescription(
            text="""
            РП-РБ 24.11 (Ричбас).
            8:20 — заехали к полякам, были вторые.
            9:00 — прошли контроль.
            09:15 — заехали к беларусам.
            10:30 — выехали с границы.
            Время польское.
            """,
            direction="PL-BY",
            # 08:20(PL) - 10:30(PL)): 2h + 10
            explicit_minutes=0,
            calculate_duration=2 * 60 + 10
        ),
        TestDescription(
            text="""
            **#отчет**** **.
            **Рп-Рб время польское **.
            14.43 выезд из Тересполя.
            14.49 подъехали и сразу за шлагбаум на паспортный.
            15.01 мост.
            16.51 паспортный бел.
            17.16 выехали с границы.
            """,
            direction="PL-BY",
            # 14:49(PL) - 17:16(PL)): 3h - 49 + 16
            explicit_minutes=0,
            calculate_duration=3 * 60 - 49 + 16
        ),
        TestDescription(
            text="""
            РП-РБ. Время наше
            21:20 стал на шлагбаум 12-м
            22:40 заехал ПЛ. Без тах фри перегнали левее на свободный пас
            23:00 заехал РБ на зеленый. Въезд по талонам.
            00:00 выехал с границы
            """,
            direction="PL-BY",
            # 21:20(BY) - 00:00(BY)): 2h + 40
            explicit_minutes=0,
            calculate_duration=2 * 60 + 40
        ),
        TestDescription(
            text="""
            Рб-Рп в 8.20 приехал в ЗО выехал от поляков в 9.40 время РБ.
            Позвали на евро пас на остальных по 4 машины было.
            """,
            direction="BY-PL",
            # 08:20(BY) - 09:40(BY)): 1h + 20
            explicit_minutes=0,
            calculate_duration=80
        ),
        TestDescription(
            text="""
            РБ-РП.
            ЗО - никого, сразу на границу.
            01.30 приехали на границу.
            01.45 прошли РБ.
            Заехали к полякам восьмыми.
            3.40 прошли поляков с полным досмотром.
            """,
            direction="BY-PL",
            # 01:30(BY) - 03:40(BY)): 2h - 10 min
            explicit_minutes=0,
            calculate_duration=2 * 60 + 10
        ),
        TestDescription(
            text="""
            Маршрут: Вильнюс - Гродно
            (через Шальчининкай, Лиду)
            Отправление из Вильнюса 25.11.2026г.:
            17:25 LT автовокзал
            17:45 LT аэропорт
            18:35 LT Шальчининкай
            Прибытие на границу LT: 18:40 LT
            Выезд с границы BY: 21:15 BY
            Прибытие в Гродно: 23:45
            Счастливого пути!
            #отчет #автобус #фаворит
            """,
            direction="LT-BY",
            # 18:40(LT) - 21:15(BY)=20:15(LT): 1h - 35 min
            explicit_minutes=0,
            calculate_duration=1 * 60 + 35
        ),
        TestDescription(
            text="""
            #отчет #eurolines.
            ** Eurolines 14:20 **.
            **Минск-Вильнюс **.
            Человек 25 в автобусе, свободно.
            14:20- выехал из Минска.
            15:40 - заехали на заправку.
            16.05 - Ошмяны.
            16:35 - Бел граница.
            17:09 - Прошли бел. границу.
            17:37 - Заехали к литовцам.
            17:08 (время литовское)- Прошли литовцев.
            17:36 - Аэропорт.
            17:47 - Вокзал.
            """,
            direction="BY-LT",
            # 16:35(BY) - 17:08(LT)=19:08(BY): 2h + 25 + 8 = 120 + 33 = 153
            explicit_minutes=0,
            calculate_duration=153
        ),
        TestDescription(
            text="""
            РБ-РП время РБ.
            Регистрация В ЗО 06.32.
            Вызов в ПП РБ 09.11.
            Выезд из ПП РП 10.50.
            """,
            direction="BY-PL",
            # 06:32(BY) - 10:50(BY): 4h - 32 + 50
            explicit_minutes=0,
            calculate_duration=4 * 60 + 18
        ),
        TestDescription(
            text="""
            #отчёт РБ-РП (время рб)
            16:10 зарегестрировался в зо
            21:15 вызвали
            22:40~ прошел рб
            00:50 - прошел рп
            """,
            direction="BY-PL",
            # 16:10(BY) - 00:50(PL): 8h - 10 + 50 min = 520 min
            explicit_minutes=0,
            calculate_duration=520
        ),
        TestDescription(
            text="""
            25.11. Минск - Вильнюс 6.30. TOKS/Eurolins.
            Выехали вовремя.
            Автобус заполнен примерно наполовину.
            9.20 Начало контроля на белорусской границе.
            10.00 Начало контроля на литовской границе.
            10.45 Выехали с литовской границы.
            11.10 Аэропорт.
            11.30 Автовокзал. Время белорусское. (10.30 местное)
            """,
            direction="BY-LT",
            # 09:20(BY) - 10:45(BY): 1h + 25 min = 85 min
            explicit_minutes=0,
            calculate_duration=85
        ),
        TestDescription(
            text="""
            Вильнюс — Гродно.
            09:00 — аэропорт Вильнюса.
            10:00 — зашли на литовский КПП.
            13:00 — прошли белорусский КПП и въехали в Беларусь.
            20:00 — Гродно.
            """,
            direction="LT-BY",
            # 10:00(LT) - 13:00(BY): 2h
            explicit_minutes=0,
            calculate_duration=120
        ),
        TestDescription(
            text="""
            #отчет.
            Минск-Вильнюс, 09:30, 23.11, Eurolines.
            09:32 выехали с автовокзала.
            10:54 остановились на заправке на 10 минут, но стояли все 15.
            11:38 Ошмяны.
            12:02 подъехали к границе.
            12:26 начался паспортный контроль РБ.
            12:02 (здесь уже лит.время) вышли на контроль у литовцев.
            12:40 выезжаем с границы.
            13:25 автовокзал Вильнюс
            """,
            direction="BY-LT",
            # 12:02(BY) - 12:40(PL)=14:40(BY): 2h 38 min = 120+38 = 158
            explicit_minutes=0,
            calculate_duration=158
        ),
        TestDescription(
            text="""
            Рб-Рп.
            Атлас Гродно-Варшава.
            5:30 - отправление.
            6:35 - бел. граница.
            8:08 - прошли бел. и подъехали на мост между границами.
            Примерно с 9 стояли на территории польской.
            12:28(11:28 PL) - прошли польскую и выехали дальше.
            13:14(12:14 PL) - приехали в Белосток.
            16:00(15:00 PL) - прибыли в Варшаву
            """,
            direction="BY-PL",
            # 06:35(BY) - 12:28(PL)==14:28(BY) : 8h-35+28 = 480-7 = 473
            explicit_minutes=0,
            calculate_duration=473
        ),
        TestDescription(
            text="""
            Выехали из Минска
            """,
            direction="BY-PL",
            explicit_minutes=0,
            calculate_duration=0
        ),
    ]

    print('Tests on border total, start,  stop ...')
    for test in tests:

        text_doc = test.text
        post = Post(id=id_doc, date=date_doc, text=text_doc, embeddings=e)
        print('.', end='')

        res = extract_border_cross_for_document(post)

        if res is None:
            print('[ERROR] Extract test failed. Returned None as result')
            print(f'[ERROR] by post: {text_doc}')
            continue
        expected_minutes = test.calculate_duration
        given_minutes = res.border_crossing_time
        if given_minutes != expected_minutes:
            print(f'[ERROR] Extract test failed on minutes. '
                  f' expected={expected_minutes}, given={given_minutes}'
                  f' text={text_doc}'
                  f' start_stop={res.start_stop}')

    # for all tests
    print()


def test_border_time_total() -> None:
    """!
    Test for total time extraction
    @return None
    """
    e = np.zeros(2)
    id_doc = 2131012
    date_doc = '2026-11-26T07:01:00+00:00'

    tests: list[TestDescription] = [
        TestDescription(
            text="""
            #отчет \n🇧🇾 РБ → 🇵🇱 РП\n\n**Время в ЗО:** 3д 8ч 16мин 9сек
            __Зарегистрирован в ЗО: 25.08.2026
            22:59:56(номер в очереди: 1549)__
            __Вызван из ЗО: 29.08.2026 07:16:05__
            **Время до паспортного контроля:** 1ч 5мин
            **Время ожидания от паспортного контроля до ПП в ЕС:** 1ч 20мин
            **Время прохождения границы на ПП ЕС (поляки/литовцы):** 2ч 25мин
            **Итого на прохождение границы:** 85ч 6мин
            **Без учета ЗО:** 4ч 50мин
            """,
            direction="BY-PL",
            explicit_minutes=5106,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            Граница РБ 🇧🇾 -> РП 🇵🇱\n\nЗарегистрировались в ЗО 26.08 в 14:30,
            где-то 1460 в очереди.\n\nВызвали 29.08 в 17:50
            Ожидание 75 часов (3 дня + 3 часа), когда регистрировались
            и в день вызова темп был быстрее,
            чем 2 дня между.\n\nГде-то 20 машин за час
            Прошли РБ - 19:15\nНа мосту 20 минут\nПрошли РП - 23:45
            С шестого канала показалось, что на рентген много отправляют.
            Граница: 6 часов
            """,
            direction="BY-PL",
            explicit_minutes=360,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            РП-РБ**
            12:28 Приехал к шлагбауму ПП РП передо мной 1 машина
            12:30 Въезд на ПП РП
            12:32-12:35 паспортный контроль РП
            12:45 Выезд с ПП РП
            13:24 Выезд с ПП РБ
            Итого 58 мин.
            Везде по зеленому. Время польское.
            """,
            direction="PL-BY",
            explicit_minutes=58,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            РП - РБ 23.11. 4:10 заехали к поляками, были
            первые. 5: 10 прошли контроль.
            5: 30 заехали к белорусам.
            7: 15 выехали с границы. Время польское.
            Итого чуть больше 3 часов
            """,
            direction="PL-BY",
            explicit_minutes=3 * 60,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            Проехали границу без проблем. Итого 1.5 часа.
            """,
            direction="NA",
            explicit_minutes=1 * 60 + 30,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            Отчет РП-РБ\nПрибыли в 20.25 время РП**\n22.05 прошли РП
            22.05 граница РБ\n23.05 прошли границу РБ.
            """,
            direction="PL-BY",
            explicit_minutes=None,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            Граница каменный заняла 1:20. Очереди на рб стороне не было.
            """,
            direction="NA",
            explicit_minutes=1 * 60 + 20,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            рб - рп, минсктранс, граница 7.5ч
            """,
            direction="BY-PL",
            explicit_minutes=7 * 60 + 30,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            РП - РБ вся граница 45 минут
            """,
            direction="PL-BY",
            explicit_minutes=45,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            #статистика.
            25.11.2026. Рп-Рб, ричбас из Варшавы  до Минска
            5.30 (пл) выезд из Варшавы.
            На польской стояли около 45 минут, РБ минут 30 паспорта + таможня,
            но с учетом ожидания и рентгена — выехали с РБ
            границы в 10.55 (пл).
            В Минске обещают быть по расписанию.
            """,
            direction="PL-BY",
            explicit_minutes=None,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            Есть свободные места на автобус Минск-Варшава?
            """,
            direction="BY-PL",
            explicit_minutes=None,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            Рейс Варшава - Гродно, 21.12, выезд 22.30(PL)
            22.30 выехали из Варшавы
            22.12 в 01.42 (PL) Польский шлагбаум первые , сразу заехали.
            5.41(BY)  заехали на РБ, были примерно 24м автобусом
            23.12 в 02.35 (BY) пошли на паспортный и таможню
            04.25 (BY) выехали  с границы, кого-то из пассажиров там оставили.
            Итого вся граница почти 25 часов,  из них  23 часа провели на РБ.
            """,
            direction="PL-BY",
            explicit_minutes=25 * 60,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            РП -РБ
            Польское время:
            25.11 среда
            12.00 МИНСК
            (3 часа граница)
            """,
            direction="PL-BY",
            explicit_minutes=3 * 60,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            РБ → РП\
            Зарегистрирован в ЗО: 09.01.2026 08: 20:42 номер в очереди: 82
            Время ожидания от паспортного контроля до ПП вЕС: ** 1 ч
            Время прохождения границы на ПП ЕС(поляки / литовцы): ** 3 ч
            Итого на прохождение границы: ** 10ч 21мин
            Без учета ЗО: **  ч
            """,
            direction="BY-PL",
            explicit_minutes=10 * 60 + 21,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            Отчет РБ-РП\nПрибыли в 02.00 время РБ**
            03.21 прошли РБ
            06.30 прошли границу РП\nНа все 4.30 мин
            """,
            direction="BY-PL",
            explicit_minutes=4 * 60 + 30,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            РП-РБ.
            Белосток - Гродно (время везде белорусское).
            19:55 приехали на границу.
            20:10 прошли контроль РП.
            20:30 зашли на контроль РБ.
            21:00 выезжаем.
            Обе границы - 1:05 ура!
            """,
            direction="PL-BY",
            explicit_minutes=1 * 60 + 5,
            calculate_duration=None
        ),
        TestDescription(
            text="""
            Для статы,
            Этот понедельник РБ-ЛТ
            21:15 - 22:30, примерно. Вся граница +- 1:15.
            Долго на бел. паспортгом , одна сотрудница была.
            """,
            direction="BY-LT",
            explicit_minutes=1 * 60 + 15,
            calculate_duration=None
        ),

    ]
    print('Tests on border time total ...')
    for test in tests:
        text_doc = test.text
        expected_minutes = test.explicit_minutes
        post = Post(id=id_doc, date=date_doc, text=text_doc, embeddings=e)
        print('.', end='')

        client = ollama.AsyncClient()
        semaphore = asyncio.Semaphore(1)

        res = asyncio.run(extract_explicit_minutes(client, semaphore, post))
        if res is None:
            print('[ERROR] Extract test failed. Returned None as result')
            print(f'[ERROR] by post: {text_doc}')
            continue
        given_minutes = res.explicit_minutes
        if given_minutes != expected_minutes:
            print(f'[ERROR] Extract test failed on minutes. '
                  f'expected={expected_minutes}, given={given_minutes}'
                  f'text={text_doc}')

        given_direction = res.direction
        expected_direction = test.direction
        if given_direction != expected_direction:
            print(f'[ERROR] Extract test failed on direction. '
                  f'expected={expected_direction}, given={given_direction}'
                  f'text={text_doc}')
    print()
