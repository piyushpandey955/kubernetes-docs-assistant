"""Answer a question from the docs, with exact quotes.

The model never writes a quote. It reads passages with numbered lines and says which lines
prove the answer. Our code then copies those lines from the docs.

Run: ./ask "How big can a ConfigMap be?"
     ./ask --part1 "How big can a ConfigMap be?"
     ./ask --part1-cheap "How big can a ConfigMap be?"
"""

import json
import sys
import time

from httpx import HTTPError
from pinecone.errors import PineconeError

from assistant.models import PARTS, ModelError
from assistant.paragraphs import write_short_prompt
from assistant.passages import VERSIONS, newest_place, numbered_lines
from assistant.search import only_other_versions, open_index, search, versions_to_search

PASSAGES = 8  # chosen with the search test, see runs 11 and 12 in experiments.md
TRIES = 2  # ask once more if the reply can't be used or the service fails


def write_prompt(question, passages):
    """Put the numbered passages and the question into one text for the model."""
    parts = []
    for number, passage in enumerate(passages, 1):
        found_in = {place.split("|")[0] for place in passage["places"]}
        versions = ", ".join(v for v in VERSIONS if v in found_in)
        lines = "\n".join(f"{n}: {line}" for n, line in numbered_lines(passage).items())
        parts.append(f"[P{number}] versions {versions} | page: {passage['title']}\n{lines}")
    return "\n\n".join(parts) + f"\n\nQuestion: {question}"


def choose_prompt(part, question, passages):
    """Write the prompt for this part. Return it, and True if it has only the best paragraphs."""
    if part.best_paragraphs:
        try:
            return write_short_prompt(question, passages), True
        except (PineconeError, HTTPError):
            pass  # the reranker is down, too slow or over its limit: send all the text, as in Part 1
    return write_prompt(question, passages), False


def copy_quote(pointer, passages):
    """Copy the lines the model points to from the docs. Raise ValueError if they don't exist."""
    names = {f"P{number}": passage for number, passage in enumerate(passages, 1)}
    passage = names.get(pointer["passage"])
    if passage is None:
        raise ValueError(f"there is no passage {pointer['passage']}")
    lines = numbered_lines(passage)
    first, last = int(pointer["from_line"]), int(pointer["to_line"])
    if first > last or first not in lines or last not in lines:
        raise ValueError(f"{pointer['passage']} has no lines {first} to {last}")
    text = "\n".join(lines[n] for n in range(first, last + 1)).strip()
    if not text:
        raise ValueError(f"lines {first} to {last} of {pointer['passage']} are empty")
    version, file, _, _ = newest_place(passage)
    return {"version": version, "file": file, "text": text}


def read_reply(reply, passages, versions):
    """Turn the model's reply into our answer. Raise ValueError if it can't be used."""
    try:
        # Take what is between the first { and the last }, in case there is text around it.
        data = json.loads(reply[reply.index("{") : reply.rindex("}") + 1])
        if data["found"] is False:
            names = ", ".join(versions)
            answer = f"I could not find an answer to this in the Kubernetes docs for {names}."
            return {"answer": answer, "quotes": []}
        quotes = [copy_quote(pointer, passages) for pointer in data["quotes"]]
        answer = data["answer"].strip()
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError(f"the JSON does not have the right shape: {error!r}") from error
    if not answer or not quotes:
        raise ValueError("an answer needs some text and at least one quote")
    return {"answer": answer, "quotes": quotes}


def answer_question(index, part, question):
    """Search, ask the model and copy the quotes. Return the answer and what it took."""
    started = time.perf_counter()
    if others := only_other_versions(question):
        ours, theirs = ", ".join(VERSIONS), ", ".join(others)
        answer = f"I only have the Kubernetes docs for {ours}, so I can't answer for {theirs}."
        nothing = ("search", "tries", "model", "tokens_in", "tokens_out")
        stats = {**dict.fromkeys(nothing, 0), "total": time.perf_counter() - started}
        return {"answer": answer, "quotes": []}, stats

    versions = versions_to_search(question)
    passages = search(index, question, PASSAGES, versions)
    prompt, is_short = choose_prompt(part, question, passages)
    # The time to choose the paragraphs counts as search time.
    stats = {"search": time.perf_counter() - started, "tries": 0}
    if part.best_paragraphs:
        stats["short_prompt"] = is_short

    messages = [("system", part.rules), ("human", prompt)]
    for _ in range(TRIES):
        stats["tries"] += 1
        try:
            reply, used = part.ask(messages)
        except ModelError as error:
            problem = error
            continue
        for name, value in used.items():
            stats[name] = stats.get(name, 0) + value
        try:
            result = read_reply(reply, passages, versions)
            break
        except ValueError as error:
            problem = error
            again = f"I can't use that: {problem}. Send the JSON again."
            messages += [("ai", reply), ("human", again)]
    else:
        raise RuntimeError(f"The model gave no usable answer after {TRIES} tries: {problem}")
    stats["total"] = time.perf_counter() - started - stats.get("left_out", 0)
    return result, stats


def main():
    """Answer the question from the command line and print the JSON."""
    flags = {"--part1": "1", "--part1-cheap": "1-cheap", "--backup": "backup"}
    words = [word for word in sys.argv[1:] if word not in (*flags, "--stats")]
    part = PARTS[next((name for flag, name in flags.items() if flag in sys.argv), "2")]
    question = " ".join(words).strip()
    if not question:
        sys.exit('Write a question, like this: ./ask "How big can a ConfigMap be?"')
    try:
        result, stats = answer_question(open_index(), part, question)
    except Exception as error:  # a missing or wrong key, no internet, a service that is down
        sys.exit(f"Error: {str(error).splitlines()[0] if str(error) else type(error).__name__}")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if "--stats" in sys.argv:
        # Printed apart from the answer, so the answer stays clean JSON.
        print(json.dumps(stats, indent=2), file=sys.stderr)


if __name__ == "__main__":
    main()
