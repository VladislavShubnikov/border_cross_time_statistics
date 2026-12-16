#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file day_stat.py
@brief Daily statistics
"""

import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from typing import get_args

import numpy as np

from analyzer import Analyzer
from border_analyze import (
    extract_border_cross_for_document,
    extract_border_cross_for_documents,
)
from border_result import Direction
from log_results import LogResult, LogResults, append_log
from post import Post
from post_embeddings import get_posts_time_border_cross
from text_scoring import get_bus_related_posts, get_strong_posts


@dataclass
class PostInfo:
    """Post info"""

    ## Post data (text, data, id, embeddings)
    post: Post

    ## Border crossing direction
    direction: str

    ##  Minutes for border crossing
    border_crossing_time: int


def _get_posts_for_day(
        analyzer: Analyzer,
        date_pre: str) -> list[Post]:
    """!
    Get posts for a given day
    @param analyzer: Analyzer object with all posts
    @param date_pre: date prefix in 'YYYY-MM-DD' format
    @return list of posts
    """
    posts = []
    num_all = len(analyzer.list_ids)
    emb = np.zeros(2)
    for i in range(num_all):
        date_post = analyzer.list_dates[i]
        if date_post.startswith(date_pre):
            id_post = analyzer.list_ids[i]
            text_post = analyzer.list_texts[i]

            post = Post(
                id=id_post,
                date=date_post,
                text=text_post,
                embeddings=emb)
            posts.append(post)
    # for all posts at all

    return posts


@dataclass
class DayInfo:
    """Day statistics"""

    ## date in YYYY-MM-DD
    date: str

    ## direction, like "LT-BY"
    direction: str

    ## median border cross time, minutes
    med_cross_time: int

    ## max border cross time, minutes
    max_cross_time: int


class DailyStatistics:
    """Daily statistics"""
    def __init__(self, file_name: str) -> None:
        """!
        Constructor
        @param file_name: name of statistics file
        """

        ## file name for statistics
        self.file_name = file_name

        ## daily information
        self.data: list[DayInfo] = []

    def file_exists(self) -> bool:
        """!
        Check if file exists
        @return True if file exists
        """
        return os.path.exists(self.file_name)

    def sort_data(self) -> None:
        """!
        Sort daily statistics: first by date, second by direction
        @return None
        """
        sorted_data = (
            sorted(self.data, key=lambda item:
                   (item.date, item.direction)))

        ## sorted (by date and direction) daily statistics
        self.data = sorted_data

    def load_data(self) -> None:
        """!
        Load data from JSON file
        @return None
        """
        with open(self.file_name, 'r', encoding='utf-8') as f:
            dict_list = json.load(f)
            self.data = [DayInfo(**item) for item in dict_list]
            self.sort_data()

    def save_data(self) -> None:
        """!
        Save data to JSON file
        @return None
        """
        self.sort_data()
        dict_list = [asdict(item) for item in self.data]
        with open(self.file_name, 'w', encoding='utf-8') as f:
            json.dump(dict_list, f, ensure_ascii=False, indent=4)

    def find_info(
            self,
            target_date: str,
            target_direction: str) -> DayInfo | None:
        """!
        Find info
        @param target_date Target date
        @param target_direction Target direction
        @return date information for given parameters
        """
        return next(
            (
                item
                for item in self.data
                if item.date == target_date and
                item.direction == target_direction
            ),
            None,
        )

    def has_info(self, date_str: str) -> bool:
        """!
        Check if statistics data exists for given date
        @param date_str Target date
        @return True if statistics exists for given date
        """
        info = next(
            (
                item
                for item in self.data
                if item.date == date_str),
            None,
            )
        return info is not None

    def add_stat(self, info: DayInfo) -> None:
        """!
        Add statistics
        @param info Statistics
        @return None
        """
        info_found = self.find_info(info.date, info.direction)
        if info_found is not None:
            info_found.max_cross_time = info.max_cross_time
            info_found.med_cross_time = info.med_cross_time
        else:
            self.data.append(info)


# -------------------------------------------------------------
def _get_stat_file_name(start_date: str, bus_only: bool) -> str:
    """!
    Get output statistics file name
    @param start_date The start date
    @param bus_only True, if need bus stat
    @return output file name
    """
    folder = 'data/data_stat'
    if not os.path.exists(folder):
        os.makedirs(folder)

    if bus_only:
        file_name = f'{folder}/day_stat_bus_{start_date}.json'
    else:
        file_name = f'{folder}/day_stat_all_{start_date}.json'
    return file_name


def calculate_day_stat_for_range(
        analyzer: Analyzer,
        date_start: str,
        date_end: str,
        bus_only: bool,
        need_log: bool) -> None:
    """!
    Calculate statistics for given dates range
    @param analyzer Given analyzer object
    @param date_start Range start date
    @param date_end Range end date
    @param bus_only True, if need bus stat
    @param need_log True, if need log
    @return None
    """

    dt_start = datetime.fromisoformat(date_start)
    dt_end = datetime.fromisoformat(date_end)

    dt_cur = dt_start
    use_async = True

    while dt_cur <= dt_end:

        date_str = dt_cur.strftime("%Y-%m-%d")

        list_posts = get_posts_time_border_cross(analyzer, date_str)

        if len(list_posts) == 0:
            # next date
            next_date = dt_cur + timedelta(days=1)
            dt_cur = next_date
            continue

        analyze_date = analyzer.start_date

        file_name = _get_stat_file_name(analyze_date, bus_only)

        daily_statistics = DailyStatistics(file_name)
        if daily_statistics.file_exists():
            daily_statistics.load_data()

        if daily_statistics.has_info(date_str):
            # next date
            next_date = dt_cur + timedelta(days=1)
            dt_cur = next_date
            continue

        print('+' * 30)
        print(f'+ Day stat {date_str} scanning ...')
        print('+' * 30)

        strong_posts = get_strong_posts(list_posts)

        print(f'All probably related posts: {len(list_posts)}')
        print(f'All strong related posts: {len(strong_posts)}')

        if bus_only:
            posts_in = get_bus_related_posts(strong_posts)
            print(f'All bus related posts: {len(posts_in)}')
        else:
            posts_in = strong_posts

        posts = []

        log_results = LogResults(logs=[])

        # filter out strange result => too fast
        min_cross_time = 20
        # filter out strange result => too long
        max_cross_time = 60 * 24 * 5

        if not use_async:
            num_posts = len(posts_in)
            for i, post in enumerate(posts_in):
                print(f'Processing post {i} / {num_posts} ...')
                result = extract_border_cross_for_document(post)
                if result is not None and result.border_crossing_time > 0:
                    dir_cross = result.direction
                    cross_time = result.border_crossing_time

                    if need_log:
                        date_str = str(
                            datetime.fromisoformat(post.date).date())

                        log = LogResult(
                            id=post.id,
                            date=date_str,
                            text=post.text,
                            border_crossing_time=cross_time,
                            direction=dir_cross,
                            explanation=result.explanation
                        )
                        log_results.logs.append(log)

                    # ignore strange results
                    if (cross_time < min_cross_time or
                            cross_time > max_cross_time):
                        continue

                    post_info = PostInfo(
                        post=post,
                        direction=dir_cross,
                        border_crossing_time=cross_time)
                    posts.append(post_info)
                    print(f'SCANNED: [{post.id}]:{dir_cross}:'
                          f'{cross_time}min. text:{post.text}')
                else:
                    print(f'NOT_FOUND: [{post.id}]:{post.text}')
            # for all slow scanning posts
        else:
            # async calls

            posts_in_batch = 4
            num_posts = len(posts_in)
            for b in range(0, num_posts, posts_in_batch):
                b_max = b + posts_in_batch
                b_max = min(b_max, num_posts)
                posts_cut = posts_in[b:b_max]

                print(f'Batch process from {b} to {b_max} ...')

                results = extract_border_cross_for_documents(posts_cut)
                for i, result in enumerate(results):
                    post = posts_cut[i]

                    if result is not None and result.border_crossing_time > 0:
                        dir_cross = result.direction
                        cross_time = result.border_crossing_time

                        if need_log:
                            date_str = str(
                                datetime.fromisoformat(post.date).date())

                            log = LogResult(
                                id=post.id,
                                date=date_str,
                                text=post.text,
                                border_crossing_time=cross_time,
                                direction=dir_cross,
                                explanation=result.explanation
                            )
                            log_results.logs.append(log)

                        # ignore strange results
                        if (cross_time < min_cross_time or
                                cross_time > max_cross_time):
                            continue

                        post_info = PostInfo(
                            post=post,
                            direction=dir_cross,
                            border_crossing_time=cross_time)
                        posts.append(post_info)
                        print(f'SCANNED: [{post.id}]:{dir_cross}:'
                              f'{cross_time}min. text:{post.text}')
                    else:
                        print(f'NOT_FOUND: [{post.id}]:{post.text}')

        print('Preliminary post scanning is done')

        if need_log:
            append_log(analyze_date, log_results)

        literal_type = get_args(Direction)[0]
        list_dirs = list(get_args(literal_type))

        for dir_cross in list_dirs:
            if dir_cross == 'NA':
                continue

            list_times = []

            for post_info in posts:
                if post_info.direction == dir_cross:
                    time_cross = post_info.border_crossing_time
                    list_times.append(time_cross)
            # for posts
            if len(list_times) > 0:
                max_time = int(np.max(list_times))
                med_time = int(np.median(list_times))

                day_info = DayInfo(
                    date=date_str,
                    direction=dir_cross,
                    med_cross_time=med_time,
                    max_cross_time=max_time)
                daily_statistics.add_stat(day_info)
        # for all cross border dirs
        daily_statistics.save_data()
        print(f'Day stat collected for {date_str}')

        # next date
        next_date = dt_cur + timedelta(days=1)
        dt_cur = next_date
    # while all days
