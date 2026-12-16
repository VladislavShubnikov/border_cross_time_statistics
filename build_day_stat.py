#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file build_day_stat.py
@brief Daily statistics build
"""

import argparse
from datetime import datetime

from analyzer import Analyzer
from day_stat import calculate_day_stat_for_range
from embeddings import Embeddings
from post import Post
from posts_loader import load_posts
from tg_scanner import valid_date


def _calc_embeddings(posts: list[Post]) -> None:
    """!
    Calculate embeddings
    @param posts List of posts
    @return None
    """
    embeddings = Embeddings()
    print('calculate embeddings for posts...')

    batch_size = 32
    num_posts = len(posts)
    for i in range(0, num_posts, batch_size):

        i_start = i
        i_end = i + batch_size
        i_end = min(i_end, num_posts)

        if i % batch_size == 0:
            print(f'\rProgress: {i}/{len(posts)}',
                  end='', flush=True)

        list_texts = [post.text for post in posts[i_start:i_end]]
        list_emb = embeddings.get_posts_embedding(list_texts)
        for k, emb in enumerate(list_emb):
            posts[i + k].embeddings = emb

    print(' ', flush=True)
    print('Embeddings calculated')


def get_args() -> tuple[str, str]:
    """!
    Get start date from args
    @return Start and end date in tuple
    """
    parser = argparse.ArgumentParser(
        description="Get date")

    parser.add_argument(
        "--start",
        type=valid_date,
        required=True,
        help="Start date in format YYY-MM-DD (например, 2025-12-10)"
    )
    parser.add_argument(
        "--transport",
        choices=["all", "bus"],
        help="Transportation type ('all' or 'bus')",
    )

    args = parser.parse_args()

    date_start = args.start
    transport_type = args.transport

    return date_start, transport_type


def build_day_stat() -> None:
    """!
    Build day stat
    @return: None
    """
    date_analyze, transport_type = get_args()

    analyzer = Analyzer(date_analyze)
    if not analyzer.has_embeddings():
        compressed = True
        list_posts = load_posts(date_analyze, compressed)
        _calc_embeddings(list_posts)
        analyzer.save_embeddings(list_posts)
        analyzer.load_embeddings()
    else:
        analyzer.load_embeddings()

    dates = analyzer.list_dates
    # first date in the end of the list
    scan_start = datetime.fromisoformat(dates[-1]).strftime('%Y-%m-%d')
    # last date is first in the list
    scan_end = datetime.fromisoformat(dates[0]).strftime('%Y-%m-%d')

    bus_only = transport_type == "bus"
    need_log = True
    calculate_day_stat_for_range(
        analyzer,
        scan_start,
        scan_end,
        bus_only,
        need_log)


if __name__ == "__main__":
    build_day_stat()
