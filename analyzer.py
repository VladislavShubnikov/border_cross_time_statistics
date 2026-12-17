#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file analyzer.py
@brief Use text embeddings for posts text semantic search
"""

import os
from datetime import datetime
from pathlib import Path

import numpy as np

from embeddings import Embeddings
from post import Post


class Analyzer:
    """Estimation with embeddings"""
    def __init__(self, start_date: str) -> None:
        """!
        Constructor
        @param start_date Start date of posts
        """
        ## Embeddings engine to create embedding vector for given text
        self.embeddings = Embeddings()

        ## List of post identifiers
        self.list_ids: list[int] = []

        ## List of dates for posts
        self.list_dates: list[str] = []

        ## List of texts for posts
        self.list_texts: list[str] = []

        ## List of embeddings, corresponding to texts
        self.list_embeddings: list[np.ndarray] = []

        ## Posts collection with start date in 'YYYY-MM-DD' format
        self.start_date = start_date

    @staticmethod
    def get_embedding_folder() -> str:
        """!
        Get embedding file folder
        @return Name of embedding folder
        """
        return 'data/data_embeddings'

    def get_embedding_file_name(self) -> str:
        """!
        Get embedding file name
        @return Name of embedding file
        """
        folder = self.get_embedding_folder()
        file_name = f'{folder}/embeddings_{self.start_date}.npz'
        return file_name

    def get_posts_file_name(self) -> str:
        """!
        Get raw posts file name
        @return name of posts file
        """
        folder = 'data/data_posts'
        file_name = f'{folder}/border_bypl_{self.start_date}.gz'
        return file_name

    def get_max_date(self) -> tuple[int, int, int]:
        """!
        Get max date of post between all posts
        @return year, month, day
        """
        d = self.list_dates[0]
        dt = datetime.fromisoformat(d)
        year = dt.year
        month = dt.month
        day = dt.day
        return year, month, day

    def get_min_date(self) -> tuple[int, int, int]:
        """!
        Get min date of posts between all posts
        @return year, month, day
        """
        d = self.list_dates[len(self.list_dates) - 1]
        dt = datetime.fromisoformat(d)
        year = dt.year
        month = dt.month
        day = dt.day
        return year, month, day

    def get_index_by_id(self, id_post: int) -> int:
        """!
        Get index of post by id
        @param id_post Identifier of post
        @return Index of post
        """
        try:
            i = self.list_ids.index(id_post)
            return i
        except ValueError:
            return -1

    def has_embeddings(self) -> bool:
        """!
        Check if embeddings file exists and its date later
        than date of posts JSON file
        @return True if exists
        """
        emb_file_name = self.get_embedding_file_name()
        posts_file_name = self.get_posts_file_name()
        if not os.path.exists(emb_file_name):
            return False

        if not os.path.exists(posts_file_name):
            return False

        # compare dates of files:
        # date(embeddings_file) > date(posts_file)
        file_emb = Path(emb_file_name)
        file_posts = Path(posts_file_name)
        date_emb = file_emb.stat().st_mtime
        date_posts = file_posts.stat().st_mtime
        return date_posts < date_emb

    def save_embeddings(self, posts: list[Post]) -> None:
        """!
        Save embeddings to compressed file
        @param posts list of posts
        @return None
        """
        ids = [post.id for post in posts]
        dates = [post.date for post in posts]
        texts = [post.text for post in posts]
        list_embs = [post.embeddings for post in posts]
        embs = np.array(list_embs)

        # create output folder if not exists
        folder = self.get_embedding_folder()
        if not os.path.exists(folder):
            os.makedirs(folder)

        file_name = self.get_embedding_file_name()

        np.savez_compressed(
            file_name,
            ids=np.asarray(ids, dtype=object),
            dates=np.asarray(dates, dtype=object),
            texts=np.asarray(texts, dtype=object),
            embeddings=embs
        )
        print(f'Embeddings saved to {file_name}')

    def load_embeddings(self) -> None:
        """!
        Load file with embeddings
        @return None
        """
        file_name = self.get_embedding_file_name()
        try:
            data = np.load(
                file_name,
                allow_pickle=True
            )
            ## List of post ids
            self.list_ids = list(data['ids'])
            ## List of post dates
            self.list_dates = list(data['dates'])
            ## List of post texts
            self.list_texts = list(data['texts'])
            ## List of post text embeddings
            self.list_embeddings = data['embeddings']

            return
        except FileNotFoundError:
            print(f"Error: file '{file_name}' not found.")
            return

        except ValueError:
            print("File has object-data Need allow_pickle=True.")
            return

    def get_similarity(self, str_a: str, str_b: str):
        """!
        Calc similarity between two strings
        @param str_a First string to compare
        @param str_b Second string to compare
        @return Cosine similarity for given strings
        """
        emb_a = self.embeddings.get_embedding(str_a)
        emb_b = self.embeddings.get_embedding(str_b)
        similarities = emb_a @ emb_b
        return float(similarities)

    def get_similar_posts_by_date(
            self,
            topic: str,
            date_str: str,
            min_embedding_score=0.4) -> list[Post]:
        """!
        Return posts subset for given date
        and related to given topic.
        topic can be "report about border crossing time"
        @param topic Test string (post text)
        @param date_str Start date
        @param min_embedding_score Minimum embedding score
        @return list of posts
        """
        # collect cut_xxx sub set of all post
        # for given date
        cut_dates = []
        cut_embeddings = []
        cut_ids = []
        cut_texts = []
        for i in range(len(self.list_ids)):
            date = self.list_dates[i]
            # check i-th post has given date
            if date.startswith(date_str):
                id_post = self.list_ids[i]
                text = self.list_texts[i]
                emb = self.list_embeddings[i]
                cut_dates.append(date)
                cut_ids.append(id_post)
                cut_texts.append(text)
                cut_embeddings.append(emb)
        # for

        out: list[Post] = []
        if len(cut_embeddings) == 0:
            return out

        topic_emb = self.embeddings.get_embedding(topic)

        # apply topic embeddings to cutted set of posts
        similarities = cut_embeddings @ topic_emb
        num_best_embeddings = 40
        num_embeddings = len(cut_embeddings)

        while True:
            if num_best_embeddings >= num_embeddings:
                break
            selected = min(num_best_embeddings, num_embeddings)
            indices = np.argsort(similarities)[::-1][:selected]

            out = []
            last_emb_score = 0
            for i in range(selected):
                index = indices[i]
                embed_score = similarities[index]
                if embed_score > min_embedding_score:
                    last_emb_score = embed_score

                    id_post = cut_ids[index]
                    date = cut_dates[index]
                    text = cut_texts[index]
                    emb = cut_embeddings[index]
                    post = Post(
                        id=id_post,
                        date=date,
                        text=text,
                        embeddings=emb)
                    out.append(post)
                # if enough similarity
            # for all candidates
            delta_score = last_emb_score - min_embedding_score
            if delta_score < 0.01:
                break
            num_best_embeddings += 40

        return out
