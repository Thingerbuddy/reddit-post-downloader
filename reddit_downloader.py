#!/usr/bin/env python3
"""
Reddit downloader using PRAW (no pushshift)

- Saves each post as JSON
- Filename = first 30 characters of title
- Optional limit N posts
"""

import argparse
import json
import os
import re
from datetime import datetime
import praw

# ---------------------------------------
# CONFIGURE -- fill these in !!!
# ---------------------------------------
CLIENT_ID     = "YOUR_CLIENT_ID"
CLIENT_SECRET = "YOUR_CLIENT_SECRET"
USER_AGENT    = "reddit-downloader-script"

# ---------------------------------------
def sanitize_filename(s: str) -> str:
    s = s.strip().replace("\n"," ")
    s = re.sub(r'[^a-zA-Z0-9_\- ]', '', s)
    return s[:30].strip().replace(" ", "_") or "unnamed"

def fetch_posts(subreddit, limit, outdir):
    os.makedirs(outdir, exist_ok=True)

    reddit = praw.Reddit(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        user_agent=USER_AGENT
    )

    print(f"Pulling {limit} posts from r/{subreddit}…")

    count = 0
    for post in reddit.subreddit(subreddit).new(limit=limit):
        data = {
            "title": post.title,
            "author": str(post.author),
            "created_utc": post.created_utc,
            "created_datetime": str(datetime.utcfromtimestamp(post.created_utc)),
            "subreddit": subreddit,
            "flair": post.link_flair_text,
            "url": post.url,
            "selftext": post.selftext
        }

        fname = sanitize_filename(data["title"]) + ".json"
        fullpath = os.path.join(outdir, fname)

        # Avoid collisions
        base = fname[:-5]
        idx = 1
        while os.path.exists(fullpath):
            fname = f"{base}_{idx}.json"
            fullpath = os.path.join(outdir, fname)
            idx += 1

        with open(fullpath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"Saved: {fname}")
        count += 1

    print(f"\nDone. Total saved: {count}")

# ---------------------------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("subreddit")
    parser.add_argument("--limit", type=int, required=True)
    parser.add_argument("--out", default="output")
    args = parser.parse_args()

    fetch_posts(args.subreddit, args.limit, args.out)

if __name__ == "__main__":
    main()