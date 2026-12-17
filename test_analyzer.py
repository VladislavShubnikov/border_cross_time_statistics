#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file test_analyzer.py
@brief Test posts analyzer
"""

from analyzer import Analyzer
from build_day_stat import calc_embeddings
from posts_loader import load_posts


def test_analyzer() -> None:
    """!
    @brief Test posts analyzer
    @return None
    """
    date_analyze = '2026-12-01'
    analyzer = Analyzer(date_analyze)
    has_emb = analyzer.has_embeddings()
    if not has_emb:
        compressed = True
        list_posts = load_posts(date_analyze, compressed)
        calc_embeddings(list_posts)
        analyzer.save_embeddings(list_posts)

    has_emb = analyzer.has_embeddings()
    assert has_emb
    analyzer.load_embeddings()
    assert len(analyzer.list_dates) > 0
    assert len(analyzer.list_ids) > 0
    assert len(analyzer.list_embeddings) > 0
    assert len(analyzer.list_texts) > 0

    index = analyzer.get_index_by_id(333)
    assert index == -1

    y, m, d = analyzer.get_min_date()
    assert y == 2026
    assert m == 12
    assert d == 1

    y, m, d = analyzer.get_max_date()
    assert y == 2026
    assert m == 12
    assert d == 14

    str_bus = 'bus from Warsaw to Minsk'
    str_tra = 'Transportation between countries'
    str_bag = 'How many personal t shirts I can put into my bag?'

    sim_bus_tra = analyzer.get_similarity(str_bus, str_tra)
    sim_bus_bag = analyzer.get_similarity(str_bus, str_bag)
    assert sim_bus_tra > sim_bus_bag

    topic = 'прохождение границы в Патерниеки, Литва, очередь, рентген'
    date_need = '2026-12-14'
    min_embed_score = 0.62
    posts_related = analyzer.get_similar_posts_by_date(
        topic,
        date_need,
        min_embed_score)

    assert len(posts_related) > 0
    has_post = any(post.id == 2143311 for post in posts_related)
    assert has_post


if __name__ == "__main__":
    test_analyzer()
