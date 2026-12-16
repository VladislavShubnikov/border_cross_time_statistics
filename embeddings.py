#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file embeddings.py
@brief Embeddings functionality
"""

import numpy as np
import ollama

## Ollama model for embeddings calculation
EMBED_MODEL = 'qwen3-embedding:0.6b'


class Embeddings:
    """
    Embedding functionality.
    Get embeddings vector for given post text
    """
    def __init__(self, model: str = EMBED_MODEL) -> None:
        """!
        Constructor
        @param model Name of model
        """

        """! @var model
        @brief model used to get embedding vector from text
        """
        self.model = model

    def get_embeddings_list(self, texts: list[str]) -> list[np.ndarray]:
        """!
        get embeddings batch
        @param texts List of texts
        @return List of embeddings
        """
        response = ollama.embed(
            model=self.model,
            input=texts
        )
        embeddings = response.embeddings
        res = [np.array(emb, dtype=np.float32) for emb in embeddings]
        return res

    def get_embedding(self, text: str) -> np.ndarray:
        """!
        Get embedding using Ollama.
        @param text Given text to embed
        @return Embedding vector
        """
        response = ollama.embed(
            model=self.model,
            input=text
        )
        embedding = response["embeddings"][0]
        return np.asarray(embedding, dtype=np.float32)

    @staticmethod
    def normalize_embedding(x: np.ndarray) -> np.ndarray:
        """!
        L2 normalize embeddings.
        After normalization, dot product == cosine similarity.
        @param x Embedding vector
        @return Normalized embedding vector
        """

        normalized = x / np.maximum(
            np.linalg.norm(x),
            1e-12
        )
        return normalized

    def get_post_embedding(self, post_text: str) -> np.ndarray:
        """!
        get post embeddings
        @param post_text: post text
        @return: post embeddings
        """
        post_embedding = self.get_embedding(post_text)
        post_embedding = self.normalize_embedding(post_embedding)
        return post_embedding

    def get_posts_embedding(self, list_text: list[str]) -> list[np.ndarray]:
        """!
        get posts embeddings
        @param list_text: list of texts
        @return: list of embeddings for given texts
        """
        list_emb = self.get_embeddings_list(list_text)
        for i in range(len(list_emb)):
            list_emb[i] = self.normalize_embedding(list_emb[i])
        return list_emb
