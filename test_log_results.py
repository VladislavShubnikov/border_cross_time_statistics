#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file test_log_results.py
@brief Test log functions
"""
import os.path

from border_result import Direction
from log_results import append_log, LogResult, LogResults

def test_log() -> None:
    """!
    Test log
    @return None
    """
    results = LogResults(logs=[])
    for i in range(1, 20):
        id_log = 1000 + i
        date_str = f'1990_12_{i:02d}'
        text = f'test {i}'
        border_crossing_time = 60 + (i * 2)
        direction: Direction = 'PL-BY'
        explanation = f' some explanation # {i}'
        r = LogResult(
            id=id_log,
            date=date_str,
            border_crossing_time=border_crossing_time,
            direction=direction,
            text=text,
            explanation=explanation)
        results.logs.append(r)

        id_log = 3000 + i
        date_str = f'1990_02_{i:02d}'
        r = LogResult(
            id=id_log,
            date=date_str,
            border_crossing_time=border_crossing_time,
            direction=direction,
            text=text,
            explanation=explanation)
        results.logs.append(r)

    # for all test
    date_check = '1990-01-01'
    append_log(date_check, results)

    file_name = f'data/data_logs/log_{date_check}.json'
    assert os.path.exists(file_name)
    os.remove(file_name)
    assert not os.path.exists(file_name)


if __name__ == "__main__":
    test_log()
