"""Test the search alone: does it find passages that prove each point of the answer?

A point can have many proofs, because the docs often say the same thing on several pages.
They are in answer_key.json. One is enough.

It uses only the tune questions, never the held_out ones.

Run: uv run python -m eval.search_test
"""

import json
import statistics
import time

from assistant.passages import ROOT, VERSIONS, read
from assistant.search import open_index, search, versions_in, versions_to_search

SIZES = [3, 5, 8, 12]  # how many passages we could send to the model
NEWEST = VERSIONS[0]
CHARS_PER_TOKEN = 3.9  # measured on our docs, only used for a rough count


def load_questions():
    """Read the tune questions that have a known answer, and add their points from the key."""
    with open(ROOT / "eval" / "questions.json", encoding="utf-8") as f:
        questions = [q for q in json.load(f) if q["group"] == "tune" and q["quotes"]]
    with open(ROOT / "eval" / "answer_key.json", encoding="utf-8") as f:
        key = json.load(f)
    return [{**q, "points": key[q["id"]]} for q in questions]


def one_line(text):
    """Join the lines, because older versions sometimes break the same sentence elsewhere."""
    return " ".join(text.split())


def proves(passage, proofs):
    """Check if a passage holds any of these sentences.

    The page does not matter, only the sentence. Some proofs list versions, because they
    are only right for those versions.
    """
    for place in passage["places"]:
        version, file, start, end = place.split("|")
        text = one_line(read(version, file)[int(start) : int(end)])
        for proof in proofs:
            if version in proof.get("versions", [version]) and proof["text"] in text:
                return True
    return False


def find_rank(passages, proofs):
    """Return the position of the first passage that proves the point, or None."""
    for rank, passage in enumerate(passages, 1):
        if proves(passage, proofs):
            return rank
    return None


def run(index, questions, pick_versions):
    """Search once per question. Keep the ranks, the text sizes and the time."""
    results = []
    for q in questions:
        started = time.perf_counter()
        passages = search(index, q["question"], max(SIZES), pick_versions(q["question"]))
        seconds = time.perf_counter() - started
        results.append(
            {
                "id": q["id"],
                "type": q["type"],
                "ranks": [find_rank(passages, point["proofs"]) for point in q["points"]],
                "chars": [len(p["text"]) for p in passages],
                "seconds": seconds,
            }
        )
    return results


def print_table(title, results):
    """Print one line for each number of passages: what was found, and how much text it is."""
    ranks = [rank for r in results for rank in r["ranks"]]
    print(f"\n  {title}")
    print("  passages | points proved | questions fully proved | tokens per question")
    for size in SIZES:
        points = sum(rank is not None and rank <= size for rank in ranks)
        full = sum(all(rank and rank <= size for rank in r["ranks"]) for r in results)
        tokens = statistics.mean(sum(r["chars"][:size]) for r in results) / CHARS_PER_TOKEN
        found = f"{points:6} of {len(ranks)} | {full:14} of {len(results)}"
        print(f"  {size:8} | {found} | {tokens:12,.0f}")


def report(name, results):
    """Print the rank of the first proof of every point, then the tables."""
    print(f"\n{name}")
    for r in results:
        print(f"  {r['id']}: {', '.join(str(rank or 'not found') for rank in r['ranks'])}")

    # Kept apart, because an average would hide how these questions do.
    depends = [r for r in results if r["type"] == "version_not_named"]
    print_table("Answer depends on the version, but none is named", depends)
    print_table("All other questions", [r for r in results if r not in depends])
    print_table("All questions", results)

    seconds = [r["seconds"] for r in results]
    median = statistics.median(seconds)
    print(f"\n  search time: median {median:.2f} s, slowest {max(seconds):.2f} s")


def main():
    """Try both ways of choosing the versions and print the results."""
    index = open_index()
    questions = load_questions()
    search(index, "What is a pod?", 1, [NEWEST])  # the first call also connects, so don't time it

    # Both ways search only the versions a question names. They differ when it names none.
    report(
        "Our rule: the version in the question, or all four",
        run(index, questions, versions_to_search),
    )
    report(
        f"To compare: the version in the question, or {NEWEST}",
        run(index, questions, lambda question: versions_in(question) or [NEWEST]),
    )


if __name__ == "__main__":
    main()
