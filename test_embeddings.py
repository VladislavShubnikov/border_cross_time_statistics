#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file test_embeddings.py
@brief Test embeddings calculation
"""

from embeddings import Embeddings


def test_embeddings() -> None:
    """!
    Test embeddings
    @return None
    """
    embeddings = Embeddings()

    e_bus1 = embeddings.get_embedding('Bus has arrived from Warshaw.')
    e_bus2 = embeddings.get_embedding('This bus from Warshaw, Poland.')
    e_bus1 = embeddings.normalize_embedding(e_bus1)
    e_bus2 = embeddings.normalize_embedding(e_bus2)
    dot = e_bus1 @ e_bus2
    assert dot > 0.77

    e_wait1 = embeddings.get_post_embedding('Пришлось подождать на границе')
    e_wait2 = embeddings.get_post_embedding('Остановились перед шлагбаумом '
                                            'на польской границе и '
                                            'ждем очередь')
    dot = e_wait1 @ e_wait2
    assert dot > 0.65

    texts = [
        'автобус Минстранс',
        'ехали на автобусе'
    ]
    embs = embeddings.get_posts_embedding(texts)
    assert len(embs) == len(texts)


if __name__ == "__main__":
    test_embeddings()
