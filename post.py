#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file post.py
@brief Strict Post structure description
"""

import numpy as np
from pydantic import BaseModel, ConfigDict, Field


class Post(BaseModel):
    """
    Post description
    embeddings is calculated
    """

    ## Special parameter to guarantee return structure strictly the same
    model_config = ConfigDict(arbitrary_types_allowed=True)

    ## post identifier
    id: int = Field(description="ID of post")

    ## post date
    date: str = Field(description="Date of post")

    ## post text
    text: str = Field(description="Text of post")

    ## post embeddings(calculated from post text)
    embeddings: np.ndarray | None = (
        Field(description="Embeddings of text in post"))
