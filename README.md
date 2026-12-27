# Border Crossing Time Predictor.

Predict land border crossing times using real traveler reports, 
Retrieval-Augmented Generation (RAG), and locally running Large Language Models (LLMs).

![Python 3.10](https://img.shields.io/badge/python-3.10-blue)
![Pydantic](https://img.shields.io/badge/pydantic-1&logo=pydantic)
![License MIT](https://img.shields.io/badge/license-MIT-yellow)
![Coverage 60](https://img.shields.io/badge/unit%20test%20coverage-60%25-brightgreen)
![Last commit](https://img.shields.io/badge/last%20commit-december%202026-green)
![Data mining](https://img.shields.io/badge/data%20mining-1?logo=semantic-release)
![RAG](https://img.shields.io/badge/RAG-1?logo=semantic-release)
![LLM](https://img.shields.io/badge/LLM-1?logo=semantic-release)
![Ollama](https://img.shields.io/badge/Ollama-1?logo=ollama)
![Qwen](https://img.shields.io/badge/qwen3-blue)

## Contents

*    [Overview](#overview)
*    [Example results](#example-results)
*    [Key features](#key-features)
*    [How it works](#how-it-works)
     *    [Collect Telegram messages](#collect-telegram-messages)
     *    [Find relevant reports](#find-relevant-reports)
     *    [Extract crossing durations](#extract-crossing-durations)
     *    [Generate statistics](#generate-statistics)
     *    [Results visualization](#results-visualization)
*    [Why is this problem challenging?](#why-is-this-problem-challenging)
     *    [Different transportation types](#different-transportation-types)
     *    [Incomplete reports](#incomplete-reports)
     *    [Missing information](#missing-information)
     *    [Delayed reports](#delayed-reports)
     *    [Different time zones](#different-time-zones)
     *    [Informal language and ambiguous expressions](#informal-language-and-ambiguous-expressions)
*    [Technical implementation](#technical-implementation)
     *    [Retrieval pipeline](#retrieval-pipeline)
     *    [Why no reranker in the pipeline](#why-no-reranker-in-the-pipeline)
     *    [LLM-based extraction](#llm-based-extraction)
     *    [Technology stack](#technology-stack)
*    [Quick start](#quick-start)
     *    [Prerequisites](#prerequisites)
	 *    [Install Ollama models](#install-ollama-models)
     *    [Configure Telegram API access](#configure-telegram-api-access)
     *    [Download Telegram messages](#download-telegram-messages)
     *    [Build daily statistics](#build-daily-statistics)
     *    [Generate diagrams](#generate-diagrams)
*    [Hardware requirements](#hardware-requirements)
*    [Limitations and accuracy](#limitations-and-accuracy)
*    [Roadmap](#roadmap)
     *    [Statistical improvements](#statistical-improvements)
     *    [Performance improvements](#performance-improvements)
     *    [Additional analysis](#additional-analysis)
*    [Testing](#testing)
     *    [Functional tests](#functional-tests)
     *    [Unit test coverage](#unit-test-coverage)
	 *    [Code quality checks](#code-quality-checks)
     *    [Documentation generation](#documentation-generation)
	 *    [Quantity and quality results](#quantity-and-quality-results)
*    [Project structure](#project-structure)
*    [References](#references)

## Overview

Planning a bus or car trip across the Belarus–Poland or
Belarus–Lithuania border? One of the biggest uncertainties
is how long the border crossing will take.

Official estimates and transportation company schedules
rarely reflect the actual situation at border checkpoints.
Meanwhile, travelers regularly share real-time crossing
reports in Telegram channels, describing waiting times,
border procedures, and completed journeys.

**Border Crossing Time Predictor** turns these unstructured
traveler reports into useful historical statistics.

The project combines semantic search, text analysis, 
and locally running LLMs to automatically identify relevant 
Telegram messages, extract border crossing durations, 
and generate daily statistics.

Use historical data from the same dates in previous years 
to get an approximate estimate of what to expect on your upcoming journey.

**Potential audience**

The project has three target audiences:
- Travelers: they want to get a more realistic idea of how long it takes to cross the border.
- Developers / AI enthusiasts: they want to see how to apply embeddings, RAG, and small, local LLMs to process unstructured text.
- Data engineers: A detailed research of cross-border processes and the development of more 
granular statistics. For example, the distribution of bus operators across all reports, 
or an analysis of the correlation between the number of 
vehicles in a queue and the time required to cross the border.

## Example results

Final statistics has following diagram representation:

![Border cross statistics Poland - Belarus](data/data_renders/render_bus_2025-12-10_PL-BY.png)


![Border cross statistics Belarus - Poland](data/data_renders/render_bus_2025-12-10_BY-PL.png)

The diagrams show aggregated border crossing times extracted from real traveler reports.

## Key features


- Real-world data: Uses traveler reports collected from Telegram channels rather than official schedule estimates.
- RAG-powered retrieval: Semantic search helps identify relevant messages in large collections of unstructured text.
- LLM-based extraction: Automatically extracts crossing durations from free-form Russian-language reports.
- Local AI processing: Uses Ollama and locally running models. No cloud AI APIs or paid LLM subscriptions are required.
- Historical statistics: Builds daily statistics for selected dates using reports from previous years.
- Bus and car reports: Supports filtering bus-related reports or analyzing all available crossing reports.
- Time zone awareness: Handles timestamps reported in different time zones when calculating crossing durations.
- Lightweight infrastructure: No vector database or expensive server infrastructure is required.


## How it works

The processing pipeline has following stages:

![Processing pipelie](doc/images/01_border_crossing.png)


### Collect Telegram messages

Download messages from Telegram channels containing traveler reports.

The source data is highly unstructured: travelers use different 
writing styles, abbreviations, informal expressions, and inconsistent timestamp formats.

### Find relevant reports

Not every Telegram message contains useful information.

The retrieval pipeline combines several techniques:
- Embedding-based semantic search.
- Text relevance scoring.
- Keyword-based filtering.

This reduces the number of messages that need expensive LLM processing.

### Extract crossing durations

Each candidate message is processed by a local LLM using Ollama.

The extraction algorithm follows two approaches:
- Look for an explicitly reported border crossing duration.
- If no explicit duration is found, identify the beginning and end of the crossing process and calculate the elapsed time.

Time zone information is taken into account when calculating durations.

### Generate statistics

Successfully extracted durations are aggregated into daily statistics for each crossing direction.

### Results visualization

The resulting data can be visualized as diagrams to help travelers understand historical crossing patterns.


## Why is this problem challenging?

Extracting structured information from financial documents or 
standardized reports is relatively straightforward. 
Traveler messages are a completely different story.

The source data consists of informal, free-form Russian
text with almost no consistent structure.

Here are some of the challenges addressed by this project.

### Different transportation types

Bus and private car travelers often use different queues and may experience significantly different crossing times.

The project supports two analysis modes:
- Bus-related reports only.
- All available reports.

However, transportation type cannot always be identified with complete certainty.

### Incomplete reports

Some messages describe an ongoing journey rather than a completed border crossing.

For example:
`Arrived at the border at 14:30. Still waiting in the queue.`

Such messages do not provide a complete crossing duration and must be excluded from final statistics.

### Missing information

A report might contain a total duration without specifying the border crossing point or direction.

For example:
`The entire border crossing took 7 hours.`

Without sufficient contextual information, such a report cannot be reliably assigned to a particular direction.


### Delayed reports

Travelers sometimes publish their reports several days after the actual journey.
Identifying the real travel date requires additional contextual analysis.
This functionality is not implemented yet.

### Different time zones

Border crossing reports may contain timestamps in Belarusian, Polish, or Lithuanian local time.

The extraction algorithm identifies time zone information and uses it when calculating elapsed time.

This is particularly important when a journey crosses midnight or when timestamps are reported using different local times.

### Informal language and ambiguous expressions

The same event can be described in dozens of different ways.

Messages may contain abbreviations, grammatical errors, incomplete sentences, or references to events described in previous messages.

This is why a combination of semantic retrieval, text scoring,
and LLM-based extraction is used instead of relying exclusively on regular expressions.


## Technical implementation

The project uses a lightweight retrieval pipeline without a dedicated vector database.

### Retrieval pipeline

1. Generate embeddings for Telegram messages.
2. Select the most relevant messages using embedding similarity.
3. Apply text relevance scoring to identify strongly related reports.
4. Perform keyword-based filtering to narrow down the candidate set.
5. Pass the remaining messages to the local LLM.

Implementation details:
- Maximum embedding similarity filtering threshold: 0.56 (experimentally determined).
- Up to 40 top-ranked messages are selected during embedding-based retrieval.
- Text scoring and keyword filtering provide additional precision.
- No vector database is required for the current dataset size (up to approximately 100,000 messages).

### Why no reranker in the pipeline

Why isn't a reranker used - either instead of or in conjunction with
text embedding similarity - to filter out messages that contain no
information about border crossing times?
Tests conducted on actual texts using
the `ms-marco-MiniLM-L-12-v2` and `ms-marco-MultiBERT-L-12`
models (via the `flashrank` framework) fail to isolate
the relevant content; they lack the necessary "depth of contextual understanding."
Consequently, such a filter would incorrectly classify any text
even tangentially related to bus travel as "relevant" for
the task of extracting information about border crossing times.

### LLM-based extraction

The extraction algorithm uses Ollama with the `qwen3:4b` model.

The processing strategy prioritizes explicit duration mentions. 
If no explicit duration is available, the algorithm attempts to extract start and end timestamps.

This approach reduces unnecessary calculations and makes it
possible to process a wide variety of informal report formats.

### Technology stack

| Component            | Technology/Description    |
| -------------------- | ------------------------- |
| Programming language | Python 3.10+              |
| LLM runtime          | Ollama                    |
| Language model       | qwen3:4b                  |
| Embedding model      | qwen3-embedding:0.6bb     |
| Data validator       | Pydantic                  |
| Semantic retrieval   | Text embeddings           |
| Visualization        | Python plotting libraries |
| Testing              | pytest                    |

## Quick start

### Prerequisites

Before running the project, make sure you have:
- Python 3.10 or higher.
- Ollama installed and running.
- At least 16 GB of system RAM.
- An NVIDIA GPU with at least 6 GB of VRAM.
- Telegram API credentials.


### Install Ollama models

Download and install Ollama.

Pull the required models:
```
ollama pull qwen3:4b
ollama pull qwen3-embedding:0.6b
```

### Configure Telegram API access

Obtain your Telegram API credentials and configure the following environment variables:

`TG_API_ID` = your_api_id
`TG_API_HASH` = your_api_hash

See `tg_scanner.py` for additional configuration details.

### Download Telegram messages

Download messages for the required date range (please, replace dates range to your own planning dates):

```
python tg_scanner.py --start 2026-12-01 --end 2026-12-14
```

### Build daily statistics

Generate border crossing statistics:

```
python build_day_stat.py --start 2026-12-10 --transport bus
```

### Generate diagrams

Render the resulting statistics:
```
python day_stat_render.py --analyze 2026-12-01 --transport bus --start 2026-12-01 --end 2026-12-14
```

## Hardware requirements

The project is designed to run on a regular desktop computer without dedicated AI infrastructure.

Recommended minimum configuration:

| Component      | Requirement    |
| -------------- | -------------- |
| System memory  | 16 GB RAM      |
| GPU            | NVidia card    |
| GPU memory     | 6 GB VRAM      |

These requirements are primarily determined by local LLM inference. 
More powerful hardware can significantly reduce processing time.


## Limitations and accuracy

Important: This project provides approximate historical estimates, not guaranteed predictions of future border crossing times.

There are several reasons for this:
- Incomplete source data: Not every traveler publishes a crossing report.
- Extraction errors: Informal messages can be ambiguous, and LLM-based extraction is not guaranteed to be correct.
- Changing border conditions: Historical statistics may become irrelevant when checkpoint regulations, political circumstances, or traffic patterns change.
- Limited historical coverage: The current approach primarily focuses on data from the corresponding dates in the previous year.
- Sample bias: Telegram reports represent only a subset of travelers and may not reflect the overall traffic situation.

**Responsibility**

Use the resulting statistics as an additional planning reference, not as a guarantee of actual travel time.
The results provided by this application cannot be used as reliable data for planning a border crossing. 
Neither the application nor its developer assumes any responsibility 
for your use of the results generated by this application.

**Telegram data usage note**

The application downloads data from a Telegram channel without 
including links to the authors of the messages or 
other private information. 
The Telethon 1.46.0 pythin package is used for the download process.

## Roadmap

Potential directions for further development:

### Statistical improvements

- Generate statistics by time of day (00:00–06:00, 06:00–12:00, 12:00–18:00, 18:00–24:00).
- Support historical data covering multiple years.
- Separate statistics for Belarusian and Polish/Lithuanian border control procedures.
- Support statistics for individual border checkpoints.
- Improve handling of delayed reports and references to previous dates.
- Extract information distributed across multiple Telegram messages and replies.
- Optimize prompt / split into several calls in order to have more stable correct results for large set of tests.

### Performance improvements

- Optimize LLM inference time.
- Introduce optional support for faster cloud-based LLM providers / heavy local models.

### Additional analysis

- Generate separate statistics for popular bus routes.
- Improve identification of transportation types.
- Improve detection and filtering of unreliable or incomplete reports.

## Testing

### Functional tests

Run the border crossing extraction tests:
```
python test_border_analyze.py
```
The test suite includes many real-world text variations covering different message structures, grammar, and timestamp formats.

### Unit test coverage

Run:
```
pytest --cov=. --cov-report=term-missing -s
```

### Code quality checks

The project supports several static analysis tools (for example):
```
flake8 analyzer.py
mypy analyzer.py
ruff check analyzer.py
```
On Windows, run:

`syntax_check.cmd`

### Documentation generation

Generate Doxygen documentation:
```
doxygen doxygen.conf
```

### Quantity and quality results

- There are about **500** text reports per day.
- Text embeddings build time: **14** seconds / all reports per one day.
- LLM data extraction time: **45** seconds / one report.

Text scoring + keyword filtering reduce the number of input texts by a factor of 4.
Bus-related keyword filtering reduces the previous set in 2-3 times.
As a result, after RAG filtering, additional filtering shrinks 
the initial number of texts by **10** times.

## Project structure

```
root/
|
|-- data/
|   |-- data_embeddings/  # Message text and generated embeddings
|   |-- data_logs/        # Extracted crossing times and LLM explanations
|   |-- data_posts/       # Raw Telegram messages
|   |-- data_renders/     # Generated statistics diagrams
|   |-- data_stat/        # Aggregated daily statistics
```

## References

1. [Download Ollama](https://ollama.com/download)
2. [LangExtract project](https://github.com/google/langextract)
3. [Prompt Patterns for Structured Data Extraction from Unstructured Text](https://www.cs.wm.edu/~dcschmidt/PDF/Prompt_Patterns_for_Structured_Data_Extraction_from_Unstructured_Text___Final.pdf)
4. [Tglens - Telegram export analytics & chat](https://github.com/undeluro/tglens)

**Contributions, suggestions, and bug reports are welcome!**

If you find this project useful, consider giving it a ⭐ on GitHub.
