"""Ask all the tune questions and save the answers, with the time and cost of each.

It uses the same code as ./ask. It does not check if the answers are right.
It never asks the held_out questions.

Run: uv run python -m eval.run part1-first
The answers go to eval/runs/part1-first.json
"""

import json
import math
import statistics
import sys
import time

from assistant.answer import MODEL, PASSAGES, answer_question, open_model
from assistant.passages import ROOT
from assistant.search import open_index

RUNS = ROOT / "eval" / "runs"
PAUSE = 2  # seconds between questions, to stay under the limits of the free services

# Price of the model in dollars for 1 million tokens (OpenRouter, 28 December 2026).
# We use a free service. This shows what it would cost to run it for real.
PRICE_IN = 0.15
PRICE_OUT = 0.47


def load_questions():
    """Read the tune questions."""
    with open(ROOT / "eval" / "questions.json", encoding="utf-8") as f:
        return [q for q in json.load(f) if q["group"] == "tune"]


def cost_of(stats):
    """Return the price of one answer in dollars. The search is not included."""
    return (stats["tokens_in"] * PRICE_IN + stats["tokens_out"] * PRICE_OUT) / 1_000_000


def ask_one(index, model, question):
    """Ask one question. If it fails, keep the error, so failures are counted too."""
    row = {"id": question["id"], "question": question["question"]}
    started = time.perf_counter()
    try:
        result, stats = answer_question(index, model, question["question"])
    except Exception as error:
        seconds = time.perf_counter() - started
        return {**row, "error": f"{type(error).__name__}: {error}"[:300], "seconds": seconds}
    return {**row, **result, "seconds": stats["total"], "cost": cost_of(stats), "stats": stats}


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
    for name in ("search", "waiting", "writing", "total"):
        times = [row["stats"][name] for row in good]
        middle = statistics.median(times)
        print(f"{name:8} | {middle:6.2f} | {p95(times):5.2f} | {max(times):7.2f}")
    print(f"\naverage cost per question: ${statistics.mean(row['cost'] for row in good):.5f}")


def main():
    """Ask every question, save the answers after each one, and print the report."""
    if len(sys.argv) != 2:
        sys.exit("Give the run a name, like this: uv run python -m eval.run part1-first")
    file = RUNS / f"{sys.argv[1]}.json"
    if file.exists():
        sys.exit(f"{file.relative_to(ROOT)} is already there. Pick another name.")
    RUNS.mkdir(exist_ok=True)

    questions = load_questions()
    index, model = open_index(), open_model()
    answer_question(index, model, "What is a pod?")  # connects first, so it is not timed

    rows = []
    for number, question in enumerate(questions, 1):
        time.sleep(PAUSE)
        row = ask_one(index, model, question)
        rows.append(row)
        saved = {"model": MODEL, "passages": PASSAGES, "answers": rows}
        file.write_text(json.dumps(saved, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        note = row.get("error", "ok")
        print(f"{number:2} of {len(questions)}  {row['id']}  {row['seconds']:5.1f} s  {note}")
    report(rows)


if __name__ == "__main__":
    main()
