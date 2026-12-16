#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file posts_loader.py
@brief Posts loader
"""

import gzip
import json
import os

from post import Post


def load_posts(date_start: str, compressed: bool) -> list[Post]:
    """!
    Load JSON with posts data
    @param date_start Start date of posts
    @param compressed True, if data stored in compressed JSON
    @return list of posts
    """
    folder = 'data/data_posts'
    suffix = 'gz' if compressed else 'json'
    file_name = f'{folder}/border_bypl_{date_start}.{suffix}'

    if not os.path.exists(file_name):
        print(f'File {file_name} not exists')
        return []

    posts = []
    data: list[dict] = []
    if compressed:
        with gzip.open(file_name, 'rt', encoding='utf-8') as gz:
            data = json.load(gz)
    else:
        with open(file_name, 'r', encoding='utf-8') as f:
            data = json.load(f)

    for post_raw in data:
        id_post = post_raw['id']
        date = post_raw['date']
        text = post_raw['text']
        if text and len(text) > 0:
            post = Post(id=id_post, date=date, text=text, embeddings=None)
            posts.append(post)

    return posts
