"""Answer a question from the docs, with exact quotes.

The model never writes a quote. It reads passages with numbered lines and says which lines
prove the answer. Our code then copies those lines from the docs.

Run: ./ask "How big can a ConfigMap be?"
"""

import json
import os
import sys
import time

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from assistant.passages import ROOT, VERSIONS, read
from assistant.search import open_index, search, versions_to_search

MODEL = "nvidia/nemotron-3.5-super-vl-120b-a12b"
MODEL_HOST = "https://integrate.api.nvidia.com/v1"
PASSAGES = 8  # chosen with the search test, see runs 11 and 12 in experiments.md
MAX_TOKENS = 600  # the longest reply we allow
TRIES = 2  # ask once more if the reply can't be used

RULES = """You answer questions about Kubernetes, using only the passages from the official docs
that you are given. Never use your own knowledge.

Each passage has a name such as P1, the Kubernetes versions it belongs to, and numbered lines.

How to answer:
- Give the direct answer first. Keep it short: one to three sentences, or the command.
- If the question names a version, answer for that version.
- If it names no version, answer for 1.38 first. Then say what is different in older versions, but
  only if the passages show a difference.
- If something changed, say in which version it changed, if the passages show it.
- Every part of the answer must be proved by a quote. For each quote, give the passage and the
  fewest lines that prove it.
- If versions differ, quote a passage for each version you talk about. If they don't, prefer a
  passage that belongs to 1.38.
- If the passages answer only a part of the question, answer that part and say what is missing.
- If the passages don't answer the question, or it is about a version you have no passages for,
  set "found" to false, "answer" to "" and "quotes" to [].

Reply with only this JSON:
{"found": true, "answer": "...", "quotes": [{"passage": "P1", "from_line": 12, "to_line": 13}]}"""


def open_model():
    """Connect to the model that writes the answers."""
    load_dotenv(ROOT / ".env")
    return ChatOpenAI(
        model=MODEL,
        base_url=MODEL_HOST,
        api_key=os.environ["NVIDIA_API_KEY"],
        temperature=0,
        timeout=60,
        stream_usage=True,  # also tell us how many tokens we used
        extra_body={
            "max_tokens": MAX_TOKENS,
            "chat_template_kwargs": {"enable_thinking": False},
        },
    )


def newest_place(passage):
    """Return the version, file, start and end of a passage, in its newest version."""
    places = [place.split("|") for place in passage["places"]]
    version, file, start, end = min(places, key=lambda place: VERSIONS.index(place[0]))
    return version, file, int(start), int(end)


def numbered_lines(passage):
    """Return the lines of a passage from the docs file, each with its line number there.

    For example {36: "A ConfigMap is not designed to ...", 37: "ConfigMap cannot exceed ..."}.
    """
    version, file, start, end = newest_place(passage)
    text = read(version, file)
    first = text.count("\n", 0, start) + 1  # line breaks before the passage, plus one
    return dict(enumerate(text[start:end].rstrip().split("\n"), first))


def write_prompt(question, passages):
    """Put the numbered passages and the question into one text for the model."""
    parts = []
    for number, passage in enumerate(passages, 1):
        found_in = {place.split("|")[0] for place in passage["places"]}
        versions = ", ".join(v for v in VERSIONS if v in found_in)
        lines = "\n".join(f"{n}: {line}" for n, line in numbered_lines(passage).items())
        parts.append(f"[P{number}] versions {versions} | page: {passage['title']}\n{lines}")
    return "\n\n".join(parts) + f"\n\nQuestion: {question}"


def ask_model(model, messages):
    """Send the messages. Return the reply, the tokens used, and the time of each stage."""
    started = time.perf_counter()
    first_word = None
    reply = None
    for piece in model.stream(messages):
        if first_word is None and piece.content:
            first_word = time.perf_counter()
        reply = piece if reply is None else reply + piece
    ended = time.perf_counter()
    first_word = first_word or ended
    usage = reply.usage_metadata or {}
    return reply.content, {
        "waiting": first_word - started,
        "writing": ended - first_word,
        "tokens_in": usage.get("input_tokens", 0),
        "tokens_out": usage.get("output_tokens", 0),
    }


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


def answer_question(index, model, question):
    """Search, ask the model and copy the quotes. Return the answer and what it took."""
    started = time.perf_counter()
    versions = versions_to_search(question)
    passages = search(index, question, PASSAGES, versions)
    stats = {"search": time.perf_counter() - started, "tries": 0}

    messages = [("system", RULES), ("human", write_prompt(question, passages))]
    for _ in range(TRIES):
        reply, used = ask_model(model, messages)
        stats["tries"] += 1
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
    stats["total"] = time.perf_counter() - started
    return result, stats


def main():
    """Answer the question from the command line and print the JSON."""
    words = [word for word in sys.argv[1:] if word != "--stats"]
    question = " ".join(words).strip()
    if not question:
        sys.exit('Write a question, like this: ./ask "How big can a ConfigMap be?"')
    try:
        result, stats = answer_question(open_index(), open_model(), question)
    except RuntimeError as error:
        sys.exit(f"Error: {error}")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if "--stats" in sys.argv:
        # Printed apart from the answer, so the answer stays clean JSON.
        print(json.dumps(stats, indent=2), file=sys.stderr)


if __name__ == "__main__":
    main()
