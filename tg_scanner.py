#!/usr/bin/env python3.10
# SPDX-FileCopyrightText: 2026 Vladislav Shubnikov
# SPDX-License-Identifier: MIT
"""! @file tg_scanner.py
@brief TG channel scanner. Download raw posts
"""

import argparse
import asyncio
import gzip
import json
import os
from datetime import date, datetime, timedelta, timezone

from telethon import TelegramClient


async def scanner(
        channel_name: str,
        date_start: str,
        date_end: str) -> list[dict]:
    """!
    TG channel scanner
    @param channel_name TG channel name
    @param date_start Start date in format YYYY-MM-DD
    @param date_end End date in format YYYY-MM-DD
    @return list of posts in form of dict
    """
    posts: list[dict] = []

    api_id_str = os.environ.get("TG_API_ID")
    if not api_id_str:
        print('[!] Error. no TG_API_ID in environment variable')
        return []
    api_hash_str = os.environ.get("TG_API_HASH")
    if not api_hash_str:
        print('[!] Error. no TG_API_HASH in environment variable')
        return []

    api_id = int(api_id_str)
    api_hash = api_hash_str

    date_range_start = (
        datetime.strptime(date_start, "%Y-%m-%d").replace(tzinfo=timezone.utc))
    date_range_end = (
        datetime.strptime(date_end, "%Y-%m-%d").replace(tzinfo=timezone.utc))
    # add 1 day to fetch final day
    date_range_end = date_range_end + timedelta(days=1)

    # Initialize the client (this will create
    # a 'telegram_scraper.session' file)
    counter = 0
    counter_line = 0
    async with TelegramClient('telegram_scraper', api_id, api_hash) as client:
        print(f"Fetching posts from {channel_name} "
              f"since {date_range_start.strftime('%Y-%m-%d')}...")

        # iter_messages yields messages from newest to oldest by default
        async for message in client.iter_messages(
                channel_name, offset_date=date_range_end):

            # progress print
            if (counter & 1023) == 0:
                print('.', end='', flush=True)
                counter_line += 1
                if (counter_line & 127) == 0:
                    print()
            counter += 1

            # get next message back time until meet end
            # date in [start ... end]
            if message.date > date_range_end:
                continue
            # Stop scanning once we reach posts older than start date
            if message.date < date_range_start:
                break

            # Extract relevant fields (skip empty service messages if needed)
            if message.text or message.media:
                c_name = channel_name.lstrip('@')
                url = f"https://t.me{c_name}/{message.id}"
                posts.append({
                    'id': message.id,
                    'date': message.date.isoformat(),
                    'text': message.text or '',
                    'views': message.views,
                    'forwards': message.forwards,
                    'has_media': bool(message.media),
                    'url': url
                })
        counter += 1
        # with messages
    print()
    return posts


def create_folder(folder: str) -> None:
    """!
    Create folder if not exists
    @param folder Name of given directory
    @return None
    """
    if not os.path.exists(folder):
        os.makedirs(folder)


def save_posts(posts: list[dict], date_start: str) -> None:
    """!
    Save posts to file
    @param posts List of posts in form of dict
    @param date_start Date string
    @return None
    """
    base_folder = 'data'
    create_folder(base_folder)
    out_folder = f'{base_folder}/data_posts'
    create_folder(out_folder)

    save_compressed = True

    if not save_compressed:
        # Save results to a UTF-8 JSON file
        out_file = f'{out_folder}/border_bypl_{date_start}.json'
        with open(out_file, 'w', encoding='utf-8') as f:
            json.dump(posts, f, ensure_ascii=False, indent=4)
    else:
        # save posts into compressed gzip file
        # compressed level == 6: best for balance size/speed
        # maximum compression level is 9.
        #
        out_file = f'{out_folder}/border_bypl_{date_start}.gz'
        with gzip.open(
                out_file,
                'wt',
                encoding='utf-8',
                compresslevel=6) as gz:
            json.dump(posts, gz, ensure_ascii=False, indent=4)

    print(f"Done! Saved {len(posts)} posts to {out_file}.")


def valid_date(date_string: str) -> str:
    """!
    Check if a date is valid
    @param date_string Date string
    @return True if valid, False if not
    """
    try:
        dt = date.fromisoformat(date_string)
        d = dt.strftime("%Y-%m-%d")
        return d
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"Wrong date format: '{date_string}'")


def get_args() -> tuple[str, str]:
    """!
    Get start and end date from args
    @return start and end dates
    """
    parser = argparse.ArgumentParser(
        description="Get dates range")

    parser.add_argument(
        "--start",
        type=valid_date,
        required=True,
        help="Start date in format YYY-MM-DD (например, 2025-12-10)"
    )
    parser.add_argument(
        "--end",
        type=valid_date,
        required=True,
        help="End date in format YYYY-MM-DD (например, 2026-01-12)"
    )

    args = parser.parse_args()

    date_start = args.start
    date_end = args.end

    # Additional check
    if date_start > date_end:
        parser.error("Date --start cant be later date --end.")
    return date_start, date_end


def main() -> None:
    """!
    Main function
    @return None
    """
    date_start, date_end = get_args()
    chanel_name = '@granica_bypl'
    list_posts = asyncio.run(scanner(chanel_name, date_start, date_end))
    save_posts(list_posts, date_start)


if __name__ == "__main__":
    main()
