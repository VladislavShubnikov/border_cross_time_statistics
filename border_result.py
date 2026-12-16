#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file border_result.py
@brief Border result output data structures for LLM result
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

## Timezone for detected border events
Timezone = Annotated[
    Literal[
        "Europe/Warsaw",
        "Europe/Vilnius",
        "Europe/Riga",
        "Europe/Minsk",
        "same"
    ],
    Field(
        description='Часовой пояс: Europe/* или same'
    )
]

## Border crossing direction
Direction = Annotated[
    Literal[
        "PL-BY",
        "LT-BY",
        "LV-BY",
        "BY-PL",
        "BY-LT",
        "BY-LV",
        "NA"
    ],
    Field(
        description='Направление перехода границы'
    )
]


class BorderTotalTime(BaseModel):
    """total time extraction"""

    ## Explicit number of minutes of extracted border crossing time
    explicit_minutes: int | None = Field(
            default=None,
            description="Явно указанная продолжительность "
                        "прохождения границы в минутах",
            ge=0,
        )

    ## Border crossing direction
    direction: Annotated[
        Direction,
        Field(
            description="Направление пересечения границы"
        )
    ]

    ## How results were extracted - detailed explanation
    explanation: Annotated[
        str,
        Field(
            description="Пояснения о том, как получены результаты"
        )
    ]


class BorderStartStop(BaseModel):
    """Start and stop time for border cross"""

    ## Extracted start time in format 'HH:MM'
    start_time: str | None = Field(
        default=None,
        description="Время начала прохождения границы, формат HH:MM",
        pattern=r'^(?:[01]\d|2[0-3]):[0-5]\d$'
    )

    ## Extracted end time in format 'HH:MM'
    end_time: str | None = Field(
        default=None,
        description="Время окончания прохождения границы, формат HH:MM",
        pattern=r'^(?:[01]\d|2[0-3]):[0-5]\d$'
    )

    ## Extracted start timezone for border cross
    start_timezone: Timezone | None = Field(
        default=None,
        description="Часовой пояс времени начала прохождения "
                    "границы: Europe/Warsaw или Europe/Vilnius или "
                    "Europe/Minsk или same"
        )

    ## Extracted end timezone for border cross
    end_timezone: Timezone | None = Field(
        default=None,
        description="Часовой пояс времени окончания прохождения "
                    "границы: Europe/Warsaw или Europe/Vilnius или "
                    "Europe/Minsk или same"
        )

    ## How results were obtained
    explanation: Annotated[
        str,
        Field(
            description="Пояснения о том, как получены результаты"
        )
    ]


class BorderResult(BaseModel):
    """! Scan result for single document"""

    ## Guarantee strict object members
    model_config = ConfigDict(extra="forbid")

    ## Original post id
    document_id: Annotated[
        int,
        Field(
            description="id исходного документа",
            default=0,
            examples=[2131107, 2170202]
        )
    ]

    ## Border crossing time in minutes
    border_crossing_time: Annotated[
        int,
        Field(
            ge=0,
            le=5760,
            description=("Явно указанная продолжительность "
                         "прохождения границы в минутах. "
                         "0, если информации недостаточно."),
            default=0
        )
    ]

    ## Both start and end time in single string
    start_stop: Annotated[
        str,
        Field(
            description="время начала-конца перехода или ''",
            default=''
        )
    ]

    ## Border cross direction
    direction: Annotated[
        Direction,
        Field(
            description="Направление пересечения границы"
        )
    ]

    ## How results were extracted - detailed explanation by LLM
    explanation: Annotated[
        str,
        Field(
            description=("Подробное объяснение, на основании "
                         "которого вычислено время."),
            default='NA'
        )
    ]
