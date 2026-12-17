#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file text_scoring.py
@brief Text scoring to filter out unrelated texts
"""

import re
import sys
from abc import ABC, abstractmethod

import pymorphy3

from post import Post

# replace pymorphy2 to pymorphy3 for Natasha compatibility
sys.modules["pymorphy2"] = pymorphy3

from natasha import (  # noqa: E402
    Doc,
    MorphVocab,
    NewsEmbedding,
    NewsMorphTagger,
    Segmenter,
)

## Total score minimum value to estimate post text as strongly related
STRONG_BARRIER = 12.9


class ScorerBase(ABC):
    """Base abstract scorer"""
    def __init__(self):
        """Constructor"""

    @abstractmethod
    def get_score(self, text: str) -> float:
        """!
        Score text
        @param text Given text to score
        @return scoring estimation
        """


class ScorerLength(ScorerBase):
    """Scorer for length"""

    def get_score(self, text: str) -> float:
        """!
        Score text
        @param text Given text to score
        @return Scoring estimation
        """
        text = text.strip()
        text = text.replace(' ', '')
        length = len(text)
        min_len = 10
        return 1.0 if length >= min_len else -100000.0


class ScorerRusLetters(ScorerBase):
    """Scorer for RusLetters"""

    def get_score(self, text: str) -> float:
        """!
        Score text
        @param text Given text to score
        @return scoring estimation
        """

        count_all = len(text)
        if count_all == 0:
            return 0.0

        pattern = r"[а-яА-ЯёЁ0-9\s.,!?;:\-\"'()]"
        count_rus = len(re.findall(pattern, text))

        pattern_space = r"[\s]"
        count_space = len(re.findall(pattern_space, text))
        score_space = count_space / count_all
        if score_space > 0.95:
            return 0.0

        pattern_letters = r"[а-яА-ЯёЁ]"
        count_letters = len(re.findall(pattern_letters, text))
        score_letters = count_letters / count_all
        if score_letters < 0.1:
            return 0.0

        score = count_rus / count_all
        return 1.0 if score > 0.7 else 0.0


class ScorerNumDigits(ScorerBase):
    """Scorer for num digits"""

    def get_score(self, text: str) -> float:
        """!
        Score text
        @param text Given text to score
        @return scoring estimation
        """
        text = text.strip()
        text = text.replace(' ', '')

        pattern_num = r"\d+(?:\.\d+)?"
        numbers_list = re.findall(pattern_num, text)
        only_numbers = ' '.join(numbers_list)

        pattern = r"[0-9:.]"
        count_digits = len(re.findall(pattern, only_numbers))
        return 1.0 if count_digits >= 2 else 0.0


class ScorerTag(ScorerBase):
    """Scorer by known tags"""

    def get_score(self, text: str) -> float:
        """!
        Score text
        @param text Given text to score
        @return Scoring estimation
        """
        text = text.strip().lower()

        pattern_tag = r'(#[а-яa-z]+)'
        count_tags = len(re.findall(pattern_tag, text))

        pattern_https = r'https://'
        count_https = len(re.findall(pattern_https, text))
        if count_https > 0:
            return -20 * count_https

        return 5.0 * count_tags if count_tags > 0 else 0.0


class ScorerKnownPairs(ScorerBase):
    """Scorer by known pairs like RP-RB"""

    def __init__(self) -> None:
        """Constructor"""

        ## Used to extract lemma from text string
        self._segmenter = Segmenter()
        ## Used to extract lemma from text string
        self._morph_vocab = MorphVocab()
        ## Used to extract lemma from text string
        self._emb = NewsEmbedding()
        ## Used to extract lemma from text string
        self._morph_tagger = NewsMorphTagger(self._emb)

    def get_score(self, text: str) -> float:
        """!
        Score text
        @param text Given text to score
        @return text score estimation
        """
        text = text.strip().lower()
        text = text.replace('-', ' ')
        text = text.replace('_', ' ')
        text = text.replace(':', ' ')
        text = text.replace('/', ' ')

        doc = Doc(text)
        # split to tokens
        doc.segment(self._segmenter)
        doc.tag_morph(self._morph_tagger)

        for token in doc.tokens:
            token.lemmatize(self._morph_vocab)

        lemmas = [token.lemma for token in doc.tokens if token.pos != "PUNCT"]

        known_pairs_good = [
            ('варшава', 'минск'),
            ('вильнюс', 'минск'),
            ('польша', 'беларусь'),
            ('литва', 'беларусь'),
            ('рп', 'рб'),
            ('пл', 'рб'),
        ]

        known_pairs_bad = [
            ('искать', 'место'),
            ('кто', 'ехать'),
            ('подсказать', 'где'),
            ('подсказать', 'обстановка'),
            ('визовый', 'центр'),
            ('страховка', 'карта'),
            ('мочь', 'взять'),
            ('мочь', 'брать'),
            ('мочь', 'забрать'),
        ]

        for pair in known_pairs_bad:
            if pair[0] in lemmas and pair[1] in lemmas:
                return -10.0

        for pair in known_pairs_good:
            if pair[0] in lemmas and pair[1] in lemmas:
                return 10.0

        first = 'граница'
        second = [
            'итого', 'вся', 'занимать', 'час',
            'занять', 'проходить', 'пройти',
            'выезжать', 'заезжать'

        ]
        for key_word in second:
            if first in lemmas and key_word in lemmas:
                return 10.0
        return 0.0


class ScorerQuestion(ScorerBase):
    """Scorer by question"""
    def __init__(self) -> None:
        """Constructor"""

        ## Used to extract lemma from text string
        self._segmenter = Segmenter()
        ## Used to extract lemma from text string
        self._morph_vocab = MorphVocab()
        ## Used to extract lemma from text string
        self._emb = NewsEmbedding()
        ## Used to extract lemma from text string
        self._morph_tagger = NewsMorphTagger(self._emb)

    def get_score(self, text: str) -> float:
        """!
        Score text
        @param text Given text to score
        @return Scoring estimation
        """
        text = text.strip().lower()
        text = text.replace('-', ' ')
        text = text.replace('_', ' ')
        text = text.replace(':', ' ')
        text = text.replace('/', ' ')

        doc = Doc(text)
        # split to tokens
        doc.segment(self._segmenter)
        doc.tag_morph(self._morph_tagger)

        for token in doc.tokens:
            token.lemmatize(self._morph_vocab)

        lemmas = [token.lemma for token in doc.tokens if token.pos != "PUNCT"]

        pattern = r'([?]+)'
        has_question = len(re.findall(pattern, text)) > 0

        if not has_question:
            return 0.0

        key_words = [
            'что', 'как',
            'подсказать', 'подсказывать', 'подскажите',
            'вернуть', 'возвращать',
            'вьезжать', 'вьехать', 'едет', 'ехать', 'едут',
            'нужна', 'нужен', 'нужный',
            'можно', 'мочь',
            'передать', 'передавать',
            'обстановка', 'ситуация'
        ]

        for key_word in key_words:
            if has_question and key_word in lemmas:
                return -100.0

        return 0


# --------------------------------------------------------

class Scorer:
    """get score from text to filter out unrelated posts"""
    def __init__(self) -> None:
        """Constructor"""

        ## List of estimators
        self.scorers = [
            ScorerQuestion(),
            ScorerRusLetters(),
            ScorerTag(),
            ScorerLength(),
            ScorerKnownPairs(),
            ScorerNumDigits()
        ]

    def get_score(self, text: str) -> float:
        """!
        Get score for text
        @param text Given text to score
        @return score of given text
        """
        score = 0.0
        for scorer in self.scorers:
            s = scorer.get_score(text)
            score += s

        return score


def get_strong_posts(posts: list[Post]) -> list[Post]:
    """!
    Get only strong posts
    @param posts List of all posts
    @return List of border-crossing theme strong related posts
    """
    print('filter out strong posts from all posts ...')
    scorer = Scorer()

    posts_out = \
        [post for post in posts if
         scorer.get_score(post.text) > STRONG_BARRIER]

    return posts_out


# --------------------------------------------
# Filter only bus-related texts
# --------------------------------------------
class BusFilter:
    """Used to filter only bus related texts"""
    def __init__(self) -> None:
        """Constructor"""

        ## keywords list to detect bus-related text
        self.bus_words = [
            'автобус', 'бас',
            'фаворит', 'автовокзал',
            'минсктранс', 'minsktrans',
            'эколайнс', 'ecolines',
            'байертранс', 'ticket-bus',
            'plusbus', 'plus-bus',
            'richbus', 'rich-bus', 'ричбас', 'ричбус',
            'визит-тур', 'визиттур',
            'атласбас', 'atlasbus',
            'infobus', 'инфобас',
            'intercars', 'интеркарс',
            'eurolines', 'евролайнс',
            'ваджентранс', 'ваджен',
            'toks', 'токс',
            'pks', 'пкс',
        ]

        ## Keyword pairs to detect bus-related text
        self.word_pairs = [
            ('варшава', 'минск'),
            ('варшава', 'пинск'),
            ('варшава', 'брест'),
            ('варшава', 'гродно'),
            ('варшава', 'гомель'),

            ('белосток', 'минск'),
            ('белосток', 'гродно'),
            ('белосток', 'брест'),
            ('белосток', 'гомель'),

            ('лодзь', 'минск'),
            ('лодзь', 'гродно'),
            ('лодзь', 'брест'),

            ('краков', 'минск'),
            ('краков', 'гродно'),
            ('краков', 'брест'),

            ('познань', 'минск'),
            ('познань', 'гродно'),
            ('познань', 'брест'),
            ('познань', 'гомель'),

            ('вроцлав', 'минск'),
            ('вроцлав', 'гродно'),
            ('вроцлав', 'брест'),

            ('гданьск', 'минск'),
            ('гданьск', 'гродно'),
            ('гданьск', 'брест'),

            ('тересполь', 'брест'),

            ('мариямполе', 'минск'),
            ('вильнюс', 'минск'),
            ('вильнюс', 'гродно'),
            ('каунас', 'минск'),
        ]

        ## required for lemma extraction
        self.segmenter = Segmenter()

        ## required for lemma extraction
        self.morph_vocab = MorphVocab()

        ## required for lemma extraction
        self.emb = NewsEmbedding()

        ## required for lemma extraction
        self.morph_tagger = NewsMorphTagger(self.emb)

    def is_bus_travel(self, text: str) -> bool:
        """!
        Check is bus travel or not by keywords
        @param text Given text to check
        @return True if text is bus travel, False otherwise
        """
        text = text.strip().lower()
        doc = Doc(text)
        # split to tokens
        doc.segment(self.segmenter)
        doc.tag_morph(self.morph_tagger)

        for token in doc.tokens:
            token.lemmatize(self.morph_vocab)

        lemmas = [token.lemma for token in doc.tokens if token.pos != "PUNCT"]
        has_bus_words = any(lemma in self.bus_words for lemma in lemmas)

        has_direction = False
        for pair in self.word_pairs:
            w0, w1 = pair
            found = w0 in lemmas and w1 in lemmas
            if found:
                has_direction = True
                break
        return has_bus_words or has_direction


def get_bus_related_posts(posts: list[Post]) -> list[Post]:
    """!
    Get only bus related posts
    @param posts List of all posts
    @return List of all bus related posts
    """
    print('filter out bus-related posts from all posts ...')
    bus_filter = BusFilter()

    posts_out = \
        [post for post in posts if
         bus_filter.is_bus_travel(post.text)]

    return posts_out
