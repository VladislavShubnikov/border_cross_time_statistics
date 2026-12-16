#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file day_stat_render.py
@brief Render daily stat
"""

import argparse
import os
import re
from datetime import date, datetime, timedelta

import matplotlib.pyplot as plt
from matplotlib import ticker

from day_stat import DailyStatistics
from tg_scanner import valid_date


def format_minutes(val: int, _) -> str:
    """!
    Function to format single minutes into hour + minute
    This function required as time formatter before
    render to output graph image
    @param val input minutes
    @param _ Not used
    @return formatted minutes
    """
    total_mins = int(val)
    if total_mins == 0:
        return '0 minutes'
    hours = total_mins // 60
    mins = total_mins % 60

    if hours == 0:
        return f'{mins} min'
    if mins == 0:
        return f'{hours} h'
    return f'{hours} h {mins} min'


def day_stat_render(
        date_analyze: str,
        transport: str,
        date_start: str,
        date_end: str) -> None:
    """!
    Render daily statistics
    @param date_analyze analyze date (YYYY-MM-DD)
    @param transport transportation type, one from ('all', 'bus')
    @param date_start range start from statistics
    @param date_end range end from statistics
    @return None
    """
    file_name = f'data/data_stat/day_stat_{transport}_{date_analyze}.json'
    stat = DailyStatistics(file_name)
    if not stat.file_exists():
        print(f'File with daily statistics {stat.file_name} not exists.')
        return
    stat.load_data()
    pattern_date = r'^20[0-2]\d-[01]\d-[0-3]\d$'

    if not re.match(pattern_date, date_start):
        print(f'start date {date_start} not fit to date format YYYY-MM-DD.')
        return
    if not re.match(pattern_date, date_end):
        print(f'end date {date_end} not fit to date format YYYY-MM-DD.')
        return

    # filter out only given dates range
    info_in_range = []
    for info in stat.data:
        if info.date >= date_start and info.date <= date_end:
            info_in_range.append(info)
    directions = [
        'BY-LT',
        'BY-PL',
        'LT-BY',
        'PL-BY'
    ]

    for direction in directions:
        list_x = []
        list_y = []
        list_z = []
        list_labels = []
        index_day = 0

        date_cur = date_start
        while date_cur <= date_end:

            info_found = next(
                (
                    info
                    for info in info_in_range
                    if info.direction == direction and
                    info.date == date_cur),
                None,
            )
            if info_found is not None:
                list_x.append(index_day)
                list_y.append(info_found.med_cross_time)
                list_z.append(info_found.max_cross_time)

                # get week day number
                d = date.fromisoformat(date_cur)
                # 0: mon, 1: tue, 2: wed, 3: thu, 4: fri, 5: sat, 6: sun
                day_index = d.weekday()
                day_names = [
                    'mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun',
                ]
                date_print = f'{date_cur} ({day_names[day_index]})'

                list_labels.append(date_print)
                index_day += 1

            # get next date
            next_day_str = (date.fromisoformat(date_cur) +
                            timedelta(days=1)).isoformat()
            date_cur = next_day_str
        # all dates

        # list_x, y, z are ready

        # style and size
        _, ax = plt.subplots(figsize=(10, 6), dpi=120)
        # plot y(x)
        ax.plot(
            list_x,
            list_y,
            label='Hours median',
            color='#1f77b4',
            linewidth=2.5,
            marker='o',
            markersize=6,
        )
        # plot z(x)
        ax.plot(
            list_x,
            list_z,
            label='Hours maximum',
            color='#ff7f0e',
            linewidth=2.5,
            marker='s',
            markersize=6,
            linestyle='--',
        )

        # title and axis labels
        title = f'Border crossing time {direction}'
        ax.set_title(
            title, fontsize=14, fontweight='bold', pad=15
        )
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Border crossing time in hours/min', fontsize=12)

        ax.set_xticks(ticks=list_x, labels=list_labels,
                      rotation=30, ha='right')

        max_mins = max(list_z)
        axis_locator_major = 30
        if max_mins > 9 * 60:
            axis_locator_major = 60
        axis_locator_minor = axis_locator_major // 2

        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_locator(ticker.MultipleLocator(axis_locator_major))
        ax.yaxis.set_minor_locator(ticker.MultipleLocator(axis_locator_minor))
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(format_minutes))

        ax.tick_params(axis='both', which='major', labelsize=10)

        # grid and legend
        ax.grid(True, which='major', linestyle='--', alpha=0.6)
        ax.grid(True, which='minor', linestyle=':', alpha=0.3)
        ax.legend(fontsize=11, frameon=True, shadow=True, loc='upper left')

        # 7. remove upper and right border
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        # auto shift margins
        plt.tight_layout()

        folder = './data/data_renders'
        if not os.path.exists(folder):
            os.makedirs(folder)

        file_name = \
            f'{folder}/render_{transport}_{date_analyze}_{direction}.png'
        plt.savefig(file_name, dpi=300)

        # plt.show()

    # for all directions


def get_args() -> tuple[str, str, str, str]:
    """!
    Get start date from args
    @return Stat start date, transport type, start date, end date
    """
    parser = argparse.ArgumentParser(
        description="Get dates")

    parser.add_argument(
        "--analyze",
        type=valid_date,
        required=True,
        help="Analyze date in format YYY-MM-DD (for ex, 2025-12-10)"
    )

    parser.add_argument(
        "--transport",
        choices=["all", "bus"],
        help="Transportation type ('all' or 'bus')",
    )

    parser.add_argument(
        "--start",
        type=valid_date,
        required=True,
        help="Start date in format YYY-MM-DD (for ex, 2025-12-10)"
    )

    parser.add_argument(
        "--end",
        type=valid_date,
        required=True,
        help="End date in format YYY-MM-DD (for ex, 2025-12-10)"
    )

    args = parser.parse_args()

    date_analyze = args.analyze
    transport = args.transport
    date_start = args.start
    date_end = args.end

    dt_analyze = datetime.fromisoformat(date_analyze)
    dt_start = datetime.fromisoformat(date_start)
    dt_end = datetime.fromisoformat(date_end)
    if dt_start > dt_end:
        print(f'Wrong dates: {dt_start} > {dt_end}')
    if dt_analyze > dt_end:
        print(f'Wrong dates: {dt_analyze} > {dt_end}')

    return date_analyze, transport, date_start, date_end


def main() -> None:
    """!
    Main function
    @return None
    """
    (
        date_analyze,
        transport,
        date_start,
        date_end) = get_args()

    day_stat_render(date_analyze, transport, date_start, date_end)


if __name__ == "__main__":
    main()
