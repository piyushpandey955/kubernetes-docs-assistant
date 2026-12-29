"""Upload the passages to Pinecone. Pinecone turns each one into an embedding.

You can stop this script at any time. The next run carries on from there.

Try it on a few passages first:  uv run python -m assistant.upload --limit 200
Upload everything:               uv run python -m assistant.upload
"""

import argparse
import json
import os
import re
import time

from dotenv import load_dotenv
from pinecone import Pinecone
from pinecone.errors.exceptions import RateLimitError

from assistant.passages import OUT as PASSAGES
from assistant.passages import ROOT

INDEX = "kubernetes-assistant"
NAMESPACE = "__default__"
DONE = ROOT / "index" / "uploaded.txt"  # ids of the passages already uploaded

BATCH_SIZE = 96  # the most passages Pinecone takes in one request
TOKENS_PER_MINUTE = 220_000  # Pinecone's free limit is 250,000
LONGEST_WORD = 1000  # Pinecone refuses words longer than 1,024 bytes


def load_passages():
    """Read the passages that assistant/passages.py saved."""
    with open(PASSAGES, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def load_done():
    """Read the ids of the passages we have already uploaded."""
    return set(DONE.read_text().split()) if DONE.exists() else set()


def break_long_words(text):
    """Put a space inside very long words, such as the example certificates.

    Only this search copy changes. Quotes are always cut from the docs.
    """
    return re.sub(rf"(\S{{{LONGEST_WORD}}})(?=\S)", r"\1 ", text)


def to_record(passage):
    """Turn one passage into the record we store in Pinecone.

    Pinecone can't store a list of objects, so each place becomes one line of
    text: version|file|start|end.
    """
    places = passage["places"]
    return {
        "_id": passage["id"],
        "chunk_text": break_long_words(passage["search_text"]),  # Pinecone embeds this field
        "title": passage["title"],
        "section": passage["section"],
        "versions": sorted({p["version"] for p in places}),
        "places": [f"{p['version']}|{p['file']}|{p['start']}|{p['end']}" for p in places],
    }


def make_batches(passages):
    """Sort the passages by length and put them in groups of BATCH_SIZE.

    Pinecone can count a short text as if it were as long as the longest one
    sent with it, so we send texts of similar length together.
    """
    passages = sorted(passages, key=lambda p: len(p["search_text"]))
    return [passages[i : i + BATCH_SIZE] for i in range(0, len(passages), BATCH_SIZE)]


def upload_batch(index, batch):
    """Upload one batch and return how many tokens Pinecone counted.

    If Pinecone says we are too fast, wait a minute and try again.
    """
    for attempt in range(3):
        try:
            reply = index.documents.upsert(
                namespace=NAMESPACE, documents=[to_record(p) for p in batch]
            )
            return reply.usage.embed_total_tokens
        except RateLimitError:
            print(f"Pinecone asked us to slow down, waiting a minute (try {attempt + 1} of 3)")
            time.sleep(60)
    raise SystemExit("Still over the limit. The free tokens for this month may be used up.")


def main():
    """Upload every passage that is not in Pinecone yet, one batch at a time."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="use only the first LIMIT passages")
    limit = parser.parse_args().limit

    load_dotenv(ROOT / ".env")
    index = Pinecone(api_key=os.environ["PINECONE_API_KEY"]).index(name=INDEX)

    done = load_done()
    todo = [p for p in load_passages()[:limit] if p["id"] not in done]
    print(f"{len(todo)} passages to upload")

    uploaded = tokens = 0
    for number, batch in enumerate(make_batches(todo), 1):
        started = time.time()
        used = upload_batch(index, batch)
        # Write down what is done, so a crash never makes us pay for it twice.
        with open(DONE, "a") as f:
            f.writelines(p["id"] + "\n" for p in batch)
        uploaded += len(batch)
        tokens += used
        if number % 10 == 0 or uploaded == len(todo):
            print(f"{uploaded} of {len(todo)} uploaded, {tokens:,} tokens used", flush=True)
        # Stay under the limit: a batch with more tokens gets a longer wait.
        if uploaded < len(todo):
            wait = used / TOKENS_PER_MINUTE * 60 - (time.time() - started)
            time.sleep(max(0, wait))


if __name__ == "__main__":
    main()
