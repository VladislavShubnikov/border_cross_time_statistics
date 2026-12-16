#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file test_extract.py
@brief Extract functionality tests
"""

from test_border_analyze import (
    test_border_cross_time,
    test_border_time_total,
    test_time_delta,
)
from text_scoring import test_bus_travel, test_score_rus, test_total_score


def test_extract_and_score() -> None:
    """!
    Test extract functionality
    @return None
    """

    test_bus_travel()
    test_score_rus()
    test_total_score()
    test_time_delta()

    # test border cross (total, start, stop)
    test_border_cross_time()

    # test for total time
    test_border_time_total()

    print('one day posts')


if __name__ == "__main__":
    test_extract_and_score()
