#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file post_embeddings.py
@brief Filter out posts with embeddings
"""

from analyzer import Analyzer
from post import Post


def get_posts_time_border_cross(
        analyzer: Analyzer,
        date_str: str) -> list[Post]:
    """!
    Get posts for given date, related
    to border cross. Using embeddings to
    filter out unrelated posts.
    @param analyzer Object analyzer
    @param date_str Date string
    @return list of posts
    """

    prompts = [
        ('Хронология: заехали в зону осмотра, заехали к полякам, '
         'выехали от белорусов'),
        'Хронология: очередь, шлагбаум, паспортный контроль, заехали',
        'Хронология: время приезда на границу, прохождение обеих границ',
        ('Хронология: зона ожидания, очередь, тайминг контроля, '
         'зона осмотра, прохождение'),
    ]

    # some test code
    need_detect_best_score = False
    if need_detect_best_score:
        embedding_score = 0.56

        ids_expected = [
            2117561,
            2117562,
            2117639,
            2117772,
            2117781,
            2117805
        ]

        while True:
            found = [False] * len(ids_expected)
            for prompt in prompts:
                posts = analyzer.get_similar_posts_by_date(
                    prompt,
                    date_str,
                    embedding_score)

                for ind, ids in enumerate(ids_expected):
                    index = next((i for i, post in
                                  enumerate(posts) if post.id == ids), -1)
                    if index != -1:
                        found[ind] = True
            num_found = sum(found)
            if num_found >= len(ids_expected):
                break

            # more wide error
            embedding_score -= 0.01
        # end all errors tuning
        print(f'Best error score is {embedding_score}')

    set_ids = set()
    unique_posts = []
    # this value was determined by test code above
    min_embedding_score = 0.56

    for prompt in prompts:
        posts = analyzer.get_similar_posts_by_date(
            prompt,
            date_str,
            min_embedding_score)

        sorted_posts = sorted(posts, key=lambda p: p.id, reverse=False)

        for post in sorted_posts:
            if post.id not in set_ids:
                set_ids.add(post.id)
                unique_posts.append(post)
    # for all possible prompts

    posts_by_date = []

    for post in unique_posts:
        if post.date.startswith(date_str):
            posts_by_date.append(post)

    posts_by_date = sorted(posts_by_date, key=lambda p: p.id, reverse=False)
    return posts_by_date
