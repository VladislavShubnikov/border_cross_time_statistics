#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file border_analyze.py
@brief Extract border cross direction, time, start, end events
"""

import asyncio
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import ollama
import pydantic

from border_result import (
    BorderResult,
    BorderStartStop,
    BorderTotalTime,
    Direction,
)
from border_sys_prompt import (
    get_border_system_prompt_start_stop,
    get_border_system_prompt_total,
)
from post import Post

## Name of Ollama model, used to LLM call
MODE_NAME = 'qwen3:4b'


def calculate_duration(
    start_time: str,
    end_time: str,
    start_timezone: str = "same",
    end_timezone: str = "same",
    start_date: str | None = None
) -> int | None:
    """!
    Calculate time difference between two
    time events, described via time of the day
    and time zone.
    If both time zone == 'same' assume that both
    events in the same tme zone.

    @param start_time event start time of the day
    @param end_time event end time of the day
    @param start_timezone event start time zone, like "Europe/Warsaw"
    @param end_timezone event end time zone, like "Europe/Warsaw"
    @param start_date event date to correct detect summer/winter time shift
    @return Number of minutes between events
    """

    try:
        t_start = time.fromisoformat(start_time)
        t_end = time.fromisoformat(end_time)

        # Режим одинакового времени

        # if start_timezone == "same" and end_timezone == "same":
        if start_timezone == end_timezone:

            start_minutes = t_start.hour * 60 + t_start.minute
            end_minutes = t_end.hour * 60 + t_end.minute

            duration = end_minutes - start_minutes

            # Переход через полночь
            if duration < 0:
                duration += 24 * 60

            return duration if duration > 0 else None

        # Для учета часовых поясов необходима дата
        if not start_date:
            return None

        tz_start = ZoneInfo(start_timezone)
        tz_end = ZoneInfo(end_timezone)

        d_start = date.fromisoformat(start_date)

        # check current and next day
        end_dates = [
            d_start,
            d_start + timedelta(days=1),
            d_start + timedelta(days=2)
        ]

        dt_start = datetime.combine(
            d_start, t_start, tzinfo=tz_start
        )

        start_utc = dt_start.astimezone(timezone.utc)

        for d_end in end_dates:

            dt_end = datetime.combine(
                d_end, t_end, tzinfo=tz_end
            )

            end_utc = dt_end.astimezone(timezone.utc)

            seconds = (end_utc - start_utc).total_seconds()

            if seconds >= 0:
                return round(seconds / 60)

        return None

    except ZoneInfoNotFoundError:
        s = (f'[EXC] Zone Info Not Found '
             f'start: {start_timezone}, end: {end_timezone}')
        print(s)
    return None


async def extract_explicit_minutes(
        client,
        semaphore,
        post: Post,
        model: str = MODE_NAME) -> BorderTotalTime | None:
    """!
    Extract total minutes from post text
    @param client Ollama client
    @param semaphore To prevent simultaneous execution
    @param post given Post
    @param model given Model to use Ollama call
    @return Total minutes or None
    """

    document_id = post.id
    document_text = post.text

    # get only date from date+time
    dt = datetime.fromisoformat(post.date)
    document_date = str(dt.date())

    sys_prompt = get_border_system_prompt_total()

    messages = [
        {
            "role": "system",
            "content": sys_prompt
        },
        {
            "role": "user",
            "content": f"""
id документа: {document_id}

ДАТА ДОКУМЕНТА: {document_date}

<document>
{document_text}
</document>

Проанализируй документ и верни результат.
"""
        }
    ]
    options = {
        'temperature': 0.0,
        # window context to fit to 4gb video memory
        'num_ctx': 8192,
        # answer limitation
        'num_predict': 8192,
        # force load all layers to gpu
        'num_gpu': 99,
    }
    async with semaphore:
        try:
            response = await client.chat(
                model=model,
                messages=messages,
                # default parameter think is False for many ollama
                # models, which is faster, but model returns
                # simplest answer without chain of thoughts.
                # In our case, we need to compare rules,
                # provided in system prompt to receive the correct answer
                think=True,
                format=BorderTotalTime.model_json_schema(),
                options=options
            )

            llm_raw = response.message.content
            if llm_raw is None or len(llm_raw) == 0:
                return None

            # check correctness
            border_total_time = BorderTotalTime.model_validate_json(llm_raw)
            return border_total_time

        except pydantic.ValidationError as exc:
            err_msg = (f'[EXC] JSON Validation '
                       f'error: {exc.json(indent=2)}')
            print(err_msg)

        except ollama.ResponseError:
            err_msg = '[EXC] Ollama response error.'
            print(err_msg)

        return None


async def extract_border_start_stop(
        client,
        semaphore,
        model: str,
        post: Post,
        direction: Direction) -> BorderStartStop | None:
    """!
    Extract border start stop time, if total cross time
    cant be determined from the post text

    @param client Ollama client
    @param semaphore To prevent simultaneous execution
    @param model given model to use Ollama call
    @param post given post
    @param direction given direction of border crossing
    @return Total minutes or None
    """

    document_id = post.id
    document_text = post.text

    # get only date from date+time
    dt = datetime.fromisoformat(post.date)
    document_date = str(dt.date())

    sys_prompt = get_border_system_prompt_start_stop()

    messages = [
        {
            "role": "system",
            "content": sys_prompt
        },
        {
            "role": "user",
            "content": f"""
id документа: {document_id}

ДАТА ДОКУМЕНТА: {document_date}
Направление пересечения границы: {direction}

<document>
{document_text}
</document>

Проанализируй документ и верни результат.
"""
        }
    ]
    options = {
        'temperature': 0.0,
        # window context to fit to 4gb video memory
        'num_ctx': 8192,
        # answer limitation
        'num_predict': 8192,
        # force load all layers to gpu
        'num_gpu': 99,
    }
    async with semaphore:
        try:
            response = await client.chat(
                model=model,
                messages=messages,
                # default parameter think is False for many ollama
                # models, which is faster, but model returns
                # simplest answer without chain of thoughts.
                # In our case, we need to compare rules,
                # provided in system prompt to receive the correct answer
                think=True,
                format=BorderStartStop.model_json_schema(),
                options=options
            )

            llm_raw = response.message.content
            if llm_raw is None or len(llm_raw) == 0:
                return None

            # check correctness
            border_start_stop = BorderStartStop.model_validate_json(llm_raw)
            return border_start_stop

        except pydantic.ValidationError as exc:
            err_msg = (f'[EXC] JSON Validation '
                       f'error: {exc.json(indent=2)}')
            print(err_msg)

        except ollama.ResponseError:
            err_msg = '[EXC] Ollama response error.'
            print(err_msg)

        return None


async def extract_border_cross_time(
        client,
        semaphore,
        post: Post,
        model: str = MODE_NAME) -> BorderResult | None:
    """!
    Extract border time with attempt to find total time,
    and stages, if cant find total result

    @param client Ollama client
    @param semaphore To prevent simultaneous execution
    @param post given post
    @param model given model to use Ollama call
    @return Border result structure or None if extraction failed

    """
    border_explicit: BorderTotalTime | None = \
        await extract_explicit_minutes(client, semaphore, post, model)

    if border_explicit is None:
        return None

    # if direction cant be detected,
    # all other results are cant be extracted
    if border_explicit.direction == "NA":
        result = BorderResult(
            document_id=post.id,
            border_crossing_time=0,
            start_stop='',
            direction="NA",
            explanation=border_explicit.explanation)
        return result

    # if we have extracted total crossing time, we need no more details
    if (border_explicit.explicit_minutes is not None and
            border_explicit.explicit_minutes > 0):

        try:
            result = BorderResult(
                document_id=post.id,
                border_crossing_time=border_explicit.explicit_minutes,
                start_stop='need not to calc, we have total crossing time',
                direction=border_explicit.direction,
                explanation=border_explicit.explanation)
            return result
        except pydantic.ValidationError as exc:
            err_msg = f'[EXC] JSON Validation: {exc.json(indent=2)} '
            print(err_msg)
            print(f'POST TEXT: {post.text}')
            return BorderResult(
                document_id=post.id,
                border_crossing_time=0,
                start_stop=f'error happen: {err_msg}',
                direction="NA",
                explanation=border_explicit.explanation)

    # at this point we know direction, but total cross time is unknown
    border_start_stop: BorderStartStop | None = (
        await extract_border_start_stop(
            client,
            semaphore,
            model,
            post,
            border_explicit.direction))

    if border_start_stop is None:
        return None

    dt = datetime.fromisoformat(post.date)
    document_date = str(dt.date())

    if (border_start_stop.start_time is not None and
            border_start_stop.end_time is not None and
            border_start_stop.start_timezone is not None and
            border_start_stop.end_timezone is not None):

        start_time = border_start_stop.start_time
        end_time = border_start_stop.end_time

        start_stop_details = ''

        if start_time == 'null' or end_time == 'null':
            minutes = 0
        else:
            calculated_time = calculate_duration(
                border_start_stop.start_time,
                border_start_stop.end_time,
                border_start_stop.start_timezone,
                border_start_stop.end_timezone,
                start_date=document_date)
            minutes = 0 if calculated_time is None else calculated_time

            start_stop_details = (f'start time={border_start_stop.start_time}'
                                  f'[{border_start_stop.start_timezone}] '
                                  f'end time={border_start_stop.end_time}'
                                  f'[{border_start_stop.end_timezone}]')

        result = BorderResult(
            document_id=post.id,
            border_crossing_time=minutes,
            start_stop=start_stop_details,
            direction=border_explicit.direction,
            explanation=border_start_stop.explanation)
        return result

    result = BorderResult(
        document_id=post.id,
        border_crossing_time=0,
        start_stop='',
        direction=border_explicit.direction,
        explanation=border_start_stop.explanation)
    return result


async def _extract(posts: list[Post]) -> list[BorderResult | None]:
    """!
    Async wrapper to extract border crossing times
    for list of posts
    @param posts: list of input posts
    @return list of extracted border crossing times
    """
    client = ollama.AsyncClient()
    max_concurrent_tasks = 4
    semaphore = asyncio.Semaphore(max_concurrent_tasks)

    tasks = [
        extract_border_cross_time(client, semaphore, post)
        for post in posts
    ]

    results = await asyncio.gather(*tasks)
    return results


def extract_border_cross_for_document(post: Post) -> BorderResult | None:
    """!
    Extract border crossing time from single post
    @param post: given post
    @return  extracted border crossing time
    """
    client = ollama.AsyncClient()
    semaphore = asyncio.Semaphore(1)

    result = asyncio.run(extract_border_cross_time(client, semaphore, post))
    return result


def extract_border_cross_for_documents(
        posts: list[Post]) -> list[BorderResult | None]:
    """!
    Extract border crossing times from list of posts
    @param posts: list of input posts
    @return list of extracted border crossing times
    """
    results = asyncio.run(_extract(posts))
    return results
