#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file log_results.py
@brief Log LLM results with explanation for deep result analysis
"""

import os
from typing import Annotated

from pydantic import BaseModel, Field

from border_result import Direction


class LogResult(BaseModel):
    """Single post extraction result"""

    ## post identifier
    id: Annotated[
        int,
        Field(
            description="post unique identifier"
        )
    ]

    ## post date
    date: Annotated[
        str,
        Field(
            description="post date in YYYY-MM-DD format"
        )
    ]

    ## post text
    text: Annotated[
        str,
        Field(
            description="post text"
        )
    ]

    ## detected border crossing time in minutes
    border_crossing_time: Annotated[
        int,
        Field(
            ge=0,
            le=5760,
            description='Explicit border crossing time',
            default=0
        )
    ]

    ## detected border crossing direction
    direction: Annotated[
        Direction,
        Field(
            description='Border cross direction'
        )
    ]

    ## received results explanation
    explanation: Annotated[
        str,
        Field(
            description=("Detailed explanation about"
                         " details of border crossing time."),
            default='NA'
        )
    ]


class LogResults(BaseModel):
    """List of results"""

    ## list of logs
    logs: Annotated[
        list[LogResult],
        Field(
            description="List of logs"
        )
    ]
# -----------------------------------------------------


def _log_folder() -> str:
    """!
    Get log folder and create it if it doesn't exist
    @return Log folder
    """
    folder = 'data/data_logs'
    if not os.path.exists(folder):
        os.makedirs(folder)
    return folder


def _log_file_name(base_date: str) -> str:
    """!
    Get log file name
    @param base_date Base date
    @return Log file name
    """
    folder = _log_folder()
    name = f'{folder}/log_{base_date}.json'
    return name


def _load_log(log_file_name: str) -> LogResults:
    """!
    Load log
    @param log_file_name Name of log file
    @return LogResults
    """
    if not os.path.exists(log_file_name):
        return LogResults(logs=[])

    with open(log_file_name, 'r', encoding='utf-8') as f:
        json_raw_text = f.read()
        results = LogResults.model_validate_json(json_raw_text)
        return results


def _save_log(log_file_name: str, results: LogResults) -> None:
    """!
    Save log
    @param log_file_name Name of log file
    @param results LogResults
    @return None
    """
    json_raw_text = results.model_dump_json(indent=2)
    with open(log_file_name, 'w', encoding='utf-8') as f:
        f.write(json_raw_text)


def append_log(base_date: str, new_results: LogResults) -> None:
    """!
    Append log
    @param base_date Base date
    @param new_results Appended results
    @return None
    """
    log_file_name = _log_file_name(base_date)
    results = _load_log(log_file_name)
    was_appended = False
    for log in new_results.logs:
        id_log = log.id
        found = any(log.id == id_log for log in results.logs)
        if not found:
            results.logs.append(log)
            was_appended = True
    # for all
    if was_appended:

        # sort result by id
        sorted_logs = sorted(results.logs, key=lambda log_obj: log_obj.id)
        results.logs = sorted_logs

        _save_log(log_file_name, results)
        print(f'Modified Log saved to {log_file_name}')
    else:
        print(f'No modification in {log_file_name}')


def test_log() -> None:
    """!
    Test log
    @return None
    """
    results = LogResults(logs=[])
    for i in range(1, 20):
        id_log = 1000 + i
        date_str = f'2024_12_{i:02d}'
        text = f'test {i}'
        border_crossing_time = 60 + (i * 2)
        direction: Direction = 'PL-BY'
        explanation = f'пояснение (explanation) # {i}'
        r = LogResult(
            id=id_log,
            date=date_str,
            border_crossing_time=border_crossing_time,
            direction=direction,
            text=text,
            explanation=explanation)
        results.logs.append(r)

        id_log = 3000 + i
        date_str = f'2025_02_{i:02d}'
        r = LogResult(
            id=id_log,
            date=date_str,
            border_crossing_time=border_crossing_time,
            direction=direction,
            text=text,
            explanation=explanation)
        results.logs.append(r)

    # for all test
    append_log('2025-01-01', results)


if __name__ == "__main__":
    test_log()
