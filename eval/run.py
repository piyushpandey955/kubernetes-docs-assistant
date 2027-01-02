"""Ask the test questions and save the answers, with the time and cost of each.

It uses the same code as ./ask. It does not check if the answers are right.
It asks the tune questions. With --all it also asks the held_out ones, but shows only their totals.

Run: uv run python -m eval.run my-run --part 2
     uv run python -m eval.run my-run --part 1 --all
The answers go to eval/runs/my-run.json
"""

import argparse
import json
import math
import statistics
import sys
import time

from assistant.answer import PASSAGES, answer_question
from assistant.models import PARTS
from assistant.passages import ROOT, VERSIONS
from assistant.search import open_index, search

RUNS = ROOT / "eval" / "runs"


def load_questions(everything=False):
    """Read the tune questions, or all of them."""
    with open(ROOT / "eval" / "questions.json", encoding="utf-8") as f:
        return [q for q in json.load(f) if everything or q["group"] == "tune"]


def cost_of(stats, part):
    """Return the price of one answer in dollars. The search is not included."""
    cached = stats.get("tokens_cached", 0) if part.price_cached is not None else 0
    tokens = (stats["tokens_in"] - cached) * part.price_in + stats["tokens_out"] * part.price_out
    return (tokens + cached * (part.price_cached or 0)) / 1_000_000 + part.price_reranker


def ask_one(index, part, question):
    """Ask one question. If it fails, keep the error, so failures are counted too."""
    row = {"id": question["id"], "question": question["question"]}
    started = time.perf_counter()
    try:
        result, stats = answer_question(index, part, question["question"])
    except Exception as error:
        seconds = time.perf_counter() - started
        return {**row, "error": f"{type(error).__name__}: {error}"[:300], "seconds": seconds}
    cost = cost_of(stats, part)
    return {**row, **result, "seconds": stats["total"], "cost": cost, "stats": stats}


def p95(values):
    """Return the time that 95 of 100 questions stay within."""
    return sorted(values)[math.ceil(0.95 * len(values)) - 1]


def report(rows):
    """Print the time and cost of the run."""
    good = [row for row in rows if "error" not in row]
    print(f"\n{len(good)} of {len(rows)} questions got a reply, {len(rows) - len(good)} failed")
    if not good:
        return
    print(f"no answer found: {sum(not row['quotes'] for row in good)}")
    print(f"needed a second try: {sum(row['stats']['tries'] > 1 for row in good)}")
    print("\nseconds  | median |   p95 | slowest")
    for name in ("search", "model", "total"):
        times = [row["stats"][name] for row in good]
        middle = statistics.median(times)
        print(f"{name:8} | {middle:6.2f} | {p95(times):5.2f} | {max(times):7.2f}")
    print(f"\naverage cost per question: ${statistics.mean(row['cost'] for row in good):.5f}")


def main():
    """Ask every question, save the answers after each one, and print the report."""
    parser = argparse.ArgumentParser()
    parser.add_argument("name", help="a name for the run, used for its file")
    parser.add_argument("--part", choices=PARTS, required=True)
    parser.add_argument("--all", action="store_true", help="ask the held_out questions too")
    options = parser.parse_args()
    part = PARTS[options.part]
    file = RUNS / f"{options.name}.json"
    if file.exists():
        sys.exit(f"{file.relative_to(ROOT)} is already there. Pick another name.")
    RUNS.mkdir(exist_ok=True)

    questions = load_questions(options.all)
    index = open_index()
    answer_question(index, part, "What is a pod?")  # connects first, so it is not timed

    rows = []
    for number, question in enumerate(questions, 1):
        time.sleep(part.pause)
        # Pinecone is slower after a few quiet seconds. A busy chat has none, so we search once first.
        search(index, "What is a pod?", PASSAGES, VERSIONS[:1])
        row = ask_one(index, part, question)
        rows.append(row)
        saved = {"model": part.model, "passages": PASSAGES, "answers": rows}
        file.write_text(json.dumps(saved, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        note = row.get("error", "ok")
        if question["group"] == "held_out":
            print(f"{number:2} of {len(questions)}  hidden question")
        else:
            print(f"{number:2} of {len(questions)}  {row['id']}  {row['seconds']:5.1f} s  {note}")
    report(rows)


if __name__ == "__main__":
    main()
