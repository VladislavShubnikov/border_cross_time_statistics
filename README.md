# RAG to retrieve border cross time statistics from the TG channel.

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

*    [Project description](#project-description)
*    [Sample results](#sample-results)
*    [Key features](#key-features)
*    [Why this task is so complicated](#why-this-task-is-so-complicated)
*    [Implementation details](#implementation-details)
*    [How to run project](#how-to-run-project)
*    [Hardware requirements](#hardware-requirements)
*    [Prerequisites](#prerequisites)
*    [Functional tests](#functional-tests)
*    [Syntax tests](#syntax-tests)
*    [Things to improve](#things-to-improve)
*    [Project structure](#project-structure)
*    [References](#references)



## Project description

Imagine you need to cross the land border between Poland and
Belarus (by bus or car) - or perhaps travel in the opposite direction,
or cross the border with Lithuania. How long will the crossing take?
Bus operator's websites provide very rough estimates.
How can you get a more accurate prediction of the crossing time
for a specific date? One approach is to download posts from 
Telegram channels dedicated to that particular border crossing 
and use an LLM (Large Language Model) to extract reports with
crossing time and build daily statistics.

This project:
1. Download post messages from special TG channel, 
related to the border cross time reports (in very unstructured text representation).
2. Select messages related to the border cross time reports,
using RAG and tricky text scoring.
3. Collect daily statistics about border crossing time for several borders,
using local LLM (via Ollama interface)
4. Render statistics in the form of a diagram.

Typical use case: 
select desired date range, for example, 20 dec - 10 jan 2026.
Download messages from the same days in the previous year (2025).
Build statistics. Predict your upcoming travel time using these statistics.

Important note:
This is a very approximate approach to predicting your future border crossing time, due to:
1. Extracted data can be non-complete (not everybody write report).
2. Previous-year statistics can be dramatically different in a comparison with the current year.
3. This solution can't guarantee 100% statistics calculation accuracy.

## Sample results

Final statistics has following diagram representation:
![Border cross statistics Poland - Belarus](data/data_renders/render_bus_2025-12-10_PL-BY.png)
![Border cross statistics Belarus - Poland](data/data_renders/render_bus_2025-12-10_BY-PL.png)

## Key features

- Designed strictly for Belarus - Poland and Belarus - Lithuanian land border crossing reports.
- Uses only local LLM. No cloud services needed! No expenses required! No pay subscriptions!
- No need to have expensive hardware. Can be run on the mass market computer with 16Gb memory and NVidia video card.

## Why this task is so complicated

Unlike financial-bound text extraction tasks, here, we have poorly structured
input text data. Better to say: completely free-form, absolutely unstructured text input.
Source text data was grabbed from border-cross-related chats in a very free form.
Extraction difficulties are multiplied by using the Russian language, where you can write
the verb "go" in 25+ forms, for example. Source text data has huge variations
in grammar, structure, pattern, and meaning. Also, a lot of posts have unrelated
meaning (like, "can i join your ride in xxx.xx.xx?",
"hello, wish good luck in border crossing", etc.) which should be filtered out
on the preliminary processing stage.

Minimum list of source-data-related difficulties:

1. Border crossing reports are mixed from the transportation perspective:
   some of them are bus-related, but most of them are private-car-related.
   Why this is important: private cars have separated queues and border crossing time
   can be different from bus-based cross-bording time.
   Usually, for bus-related reports, users mention source and destination
   city for their travel. But there are a lot of exceptions in raw data.
   Car-related posts can be detected by the words "x-ray scanning", but this is
   not a complete correct condition.

   This solution has the functionality to filter out only bus-related reports
   and all reports. Of course, this task can't be done with 100% assurance:
   people can write car-related reports in the same form as bus-related report.

2. Some posts are in the non-finished form. For example: we have arrived at
   the border at xx:xx, and still waiting.

   This solution can detect lack of required data and ignore such posts.

3. Some posts have non-complete data, which can't be used for final statistics:
   "All border crossing time is 7 hours". Here there is no information about
   particular border, and direction of crossing.

   This solution can detect this kind of non-completeness.

4. A lot of posts have references to some date before. This is very typical:
   people can write border cross reports a few days later than their actual
   date.

   This is not done.

5. Sometimes information can be extracted from several posts, which should be
   consider like dialog. For example:
   post: Who knows how much time to cross the border today?
   answer in several posts later: 6 hours.

   This is not done.

6. Some reports have time events connected to the different time zones.
   Time zones are extracted with time values, and used in the time difference
   calculations.

## Implementation details

- No vector database is used: the first stage of related posts selection by embeddings
  require processing not more than 100 000 texts, so vector database usage here
  is redundant.
- Minimum embedding similarity score (0.56) was defined by experiment, please
  see `post_embeddinigs.py` for more details.
- Top 40 posts are selected by embedding comparison. Please, see `analyzer.py`
  for more details.
- Strong-related (by border-crossing theme) posts are selected from posts set, received in the previous step
  using text scoring. Please, see `text_scoring.py` for implementation details.
- Final narrowing is performed with the simple keyword search technique,
  please, see function `get_bus_related_posts`.
- Each post in the list from the previous step is passed into the LLM time retrieval algorithm:
  1) Try to find explicit border cross time mentions (Ollama call is used)
  2) If not found, try to extract start and end cross bording time (Ollama call is used)
  3) Calculate the number of minutes between the start and end time, using post date and 
     time zone information, retrieved from post text.


## How to run project

Stages to build border statistics:

1. Download raw posts from TG channel:

```
python tg_scanner.py --start 2026-12-01 --end 2026-12-14
```

2. Build daily statistics from raw posts:

```
python build_day_stat.py --start 2026-12-10 --transport bus
```

3. Create render images with statistics:

```
python day_stat_render.py --analyze 2026-12-01 --transport bus --start 2026-12-01 --end 2026-12-14
```


## Hardware requirements

It is important to run the project on the computer with
the following capabilities:
- Memory 16GB or more.
- Video card, compatible with NVidia, with 6GB video memory or more.

Why these requirements are important: under the hood, the project invokes 
LLM functionality, which is better to run on a more or less powerful PC.
Otherwise, model inference performance time can be increased dramatically.

## Prerequisites

- Python 3.10 or higher.
- Ollama server, installed on computer.
- Download the following ollama models: `qwen3:4b`, `qwen3-embedding:0.6b`.
- Has Telegram API id and hash string. Please, see `tg_scanner.py` for more details.
  Setup OS environmet variables: TG_API_ID, TG_API_HASH.


## Functional tests

Main data extraction functionality test can be run with:
```
pytest test_border_analyze.py -s
```

This test uses many post texts to extract border cross time.
There are large variations of texts (by structure, grammar, etc.) used in tests.

Get unit-test coverage:
```
pytest --cov=. --cov-report=term-missing -s
```

### Syntax tests

Project files can be tested like:
- `flake8 analyzer.py`
- `mypy analyzer.py`
- `ruff check analyzer.py`

You can run `syntax_check.cmd` to check all files (Windows only).

Create doxygen auto documentation:

`doxygen doxygen.conf`

## Things to improve

Tasks, which can be considered to improve this solution.

**Functionality**

- Create border crossing time statistics by part of the day (0-6, 6-12, 12-18, 18-24)
  instead of statistics by whole day. This is important for "busy days" like days before
  Christmas, NY, long weekends, official school vacations, etc.

  Why not implemented in the draft version:
  In most cases this is not required. Only for "heavy days" like ususal
  holydays or special weekends situation on the border can be changed
  dramatically during several hours.

- Create border crossing statistics for 2-3 year behind the current date.

  Why not implemented in the draft version:
  Need a lot of scanning and detections. It can cost a week or so for
  running extraction on such huge amount of data.
  Other reason: the situation on the border is almost directly related to
  the politics, which can change dramatically in a moment, so the "old"
  experience can be not related to the current situation.

- Separate statistics for cross on two sides of the border. There are a lot of cases,
  when inspection on the Polish side of the border is significantly longer then 
  on the Belarus side.

  Why not implemented in the draft version:

  Detection of these values can make extraction functionality more complicated and slow
  as a result. Finally, the result digits can be used to select "fast route" and
  it is not important which part of the border we have delays. Only the final
  time of the border crossing is essential.
  Main motivation: there are a lot of posts when people report in a very short style like:
  "both border checkpoints are passed in 3 hours", so no particular parts details
  are represented.

- Separate statistics for known bus routes, for example: 
  Vilnius - Minsk, Kaunas - Minsk. Such kinds of statistics can be valuable for
  travelers, who plan exact bus route.

  Why not implemented in the draft version:

  Both mentioned buses routed crosses the border at the same point, and we actually collect
  information related to the border point, not to a particular bus/car route.

- Separate statistics for different border crossing points between the same countries.
  For example, there are at least three border-cross points between Belarus and Poland:
  Brest - Terespol, Berestovitsa - Bobrovniki, Bruzgi - Kuznitsa Belostotskaya

  Why not implemented in the draft version:

  Most of the buses are used at the same "popular" border crossing point, Brest - Terespol for
  the example above. Separation will increase extraction function complexity. But can
  be reasoned due to the ignoring of the non-related statistics (possible outliers).


**Performance**

- The most problematic parts of the solution are:
  analyze_document / analyze_document_async calls, which uses relatively slow
  ollama calls with the local model qwen3:4b.

  Ways to improve:
  - Use cheap but significantly faster cloud AI calls, like openAI, openRouter interfaces.

## Project structure

```
root
|-- data
    |-- data_embeddings Post data: text and generated embeddings
    |-- data_logs       Each successfully extracted time data, with source text, and LLM explanation
    |-- data_posts      Raw posts data (texts), downloaded from TG channel
    |-- data_renders    Folder where result diagram is rendered
    |-- data_stat       Result daily statistcs on every border cross direction

```

## References

1. [Download Ollama](https://ollama.com/download)
2. [LangExtract project](https://github.com/google/langextract)
3. [Prompt Patterns for Structured Data Extraction from Unstructured Text](https://www.cs.wm.edu/~dcschmidt/PDF/Prompt_Patterns_for_Structured_Data_Extraction_from_Unstructured_Text___Final.pdf)
