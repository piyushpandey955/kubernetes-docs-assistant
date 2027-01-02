"""Send the model only the paragraphs that match the question, to make an answer cheaper.

The 8 passages are split into paragraphs. A reranker (BGE, on Pinecone) reads the question and one
paragraph together, and gives a score from 0 to 1. We send only the best ones, without link
addresses and website codes. The line numbers stay the same, so our code still copies every quote
from the docs, unchanged.
"""

import re
from dataclasses import dataclass, field
from functools import cache

from pinecone import Pinecone, RetryConfig

from assistant.passages import CODE_MARK, HEADING, VERSIONS, numbered_lines, search_text
from assistant.search import read_key

RERANKER = "bge-reranker-v2-m3"
RERANKER_TIMEOUT = 3  # seconds, most calls take about half a second
MAX_PARAGRAPHS = 100  # the most that the reranker takes in one call

MAX_TEXT = 4750  # characters to send, about half of what the 8 passages have (row 53)
MIN_SCORE = 0.1  # leave out paragraphs under this score (row 57)
ALWAYS_SEND = 3  # but always send the best ones

# Website codes that only draw a box or a tab around the text.
BOXES = "note|warning|caution|tabs|tab|table|comment|alert|details|mermaid"


@dataclass
class Paragraph:
    """Some lines of a passage that belong together."""

    passage: int  # 0 is the first passage
    lines: dict  # line number and text
    versions: set
    also_in: set = field(default_factory=set)  # other versions with the same text

    @property
    def text(self):
        return "\n".join(self.lines.values())

    @property
    def size(self):
        """The number of characters it adds to the prompt."""
        return sum(len(f"{number}: {line}\n") for number, line in self.lines.items())


def split_passage(lines):
    """Split the lines of a passage at its empty lines, but never inside a code example.

    A heading stays with the text after it, and so does a line that ends with a colon.
    """
    paragraphs, current = [], {}
    in_code = in_settings = False
    for number, line in lines.items():
        # The settings block at the top of a page, between two --- lines, stays whole too.
        is_settings_mark = line.strip() == "---" and (number == 1 or in_settings)
        if CODE_MARK.match(line) or is_settings_mark:
            in_code = not in_code
            in_settings = number == 1
        if line.strip() or in_code:
            current[number] = line
        elif current:
            last = list(current.values())[-1].rstrip()
            only_heading = len(current) == 1 and HEADING.match(last)
            if not last.endswith(":") and not only_heading:
                paragraphs.append(current)
                current = {}
    if current:
        paragraphs.append(current)
    return paragraphs


def split_passages(passages):
    """Split all passages. The same paragraph in two passages is kept once, with all its versions."""
    found = {}
    for position, passage in enumerate(passages):
        versions = {place.split("|")[0] for place in passage["places"]}
        for lines in split_passage(numbered_lines(passage)):
            paragraph = Paragraph(position, lines, versions)
            same = found.setdefault(" ".join(paragraph.text.split()), paragraph)
            same.also_in |= versions - same.versions
    return list(found.values())


@cache
def open_reranker():
    """Connect to Pinecone once. It gets one short try, because we can go on without it."""
    return Pinecone(
        api_key=read_key("PINECONE_API_KEY"),
        timeout=RERANKER_TIMEOUT,
        retry_config=RetryConfig(max_retries=0),
    ).inference


def score_paragraphs(question, passages, paragraphs):
    """Ask the reranker how well each paragraph matches the question, from 0 to 1."""
    texts = [search_text(passages[p.passage]["title"], "", p.text) for p in paragraphs]
    reply = open_reranker().rerank(
        model=RERANKER,
        query=question,
        documents=[{"text": text} for text in texts[:MAX_PARAGRAPHS]],
        return_documents=False,
        parameters={"truncate": "END"},
    )
    scores = [0.0] * len(paragraphs)
    for result in reply.data:
        scores[result.index] = result.score
    return scores


def choose_paragraphs(paragraphs, scores):
    """Return the best paragraphs that fit into MAX_TEXT, in the order of the passages."""
    best_first = sorted(range(len(paragraphs)), key=lambda i: -scores[i])
    chosen, size = [], 0
    for place, i in enumerate(best_first):
        if size + paragraphs[i].size > MAX_TEXT:
            continue
        size += paragraphs[i].size
        if scores[i] >= MIN_SCORE or place < ALWAYS_SEND:
            chosen.append(i)
    return [paragraphs[i] for i in sorted(chosen)]


def clean_line(line):
    """Remove link addresses and website codes, but keep their words."""
    line = re.sub(r"<!--.*?-->", "", line)
    line = re.sub(r'\{\{<\s*glossary_tooltip[^>]*?\btext="(.*?)".*?>\}\}', r"\1", line)
    line = re.sub(
        r'\{\{<\s*glossary_tooltip[^>]*?term_id="(.*?)".*?>\}\}',
        lambda code: code[1].replace("-", " "),
        line,
    )
    # {{< feature-state for_k8s_version="v1.29" state="stable" >}} says something, so keep it.
    line = re.sub(
        r"\{\{<\s*feature-state\s+(.*?)\s*/?>\}\}",
        lambda code: f"(feature state: {' '.join(re.findall(r'"(.*?)"', code[1]))})",
        line,
    )
    line = re.sub(r'\{\{%\s*heading\s+"(.*?)"\s*%\}\}', r"\1", line)
    line = re.sub(rf"\{{\{{[<%]\s*/?\s*(?:{BOXES})\s*/?\s*[>%]\}}\}}", "", line)
    line = re.sub(r"\s*\{#[^}]*\}\s*$", "", line)
    link = r"!?\[([^\]]+)\]\((?:[^()\s]|\([^()]*\))*(?:\s+\"[^\"]*\")?\)"
    return re.sub(link, r"\1", line)


def write_short_prompt(question, passages):
    """Write the prompt with only the best paragraphs. Fails if the reranker can't be reached."""
    paragraphs = split_passages(passages)
    scores = score_paragraphs(question, passages, paragraphs)
    chosen = choose_paragraphs(paragraphs, scores)

    parts = []
    for position, passage in enumerate(passages):
        mine = [p for p in chosen if p.passage == position]
        if not mine:
            continue
        versions = ", ".join(v for v in VERSIONS if v in mine[0].versions)
        part = [f"[P{position + 1}] versions {versions} | page: {passage['title']}"]
        in_code = False
        for paragraph in mine:
            if paragraph.also_in:
                others = ", ".join(v for v in VERSIONS if v in paragraph.also_in)
                part.append(f"(the next lines are the same in {others})")
            for number, line in paragraph.lines.items():
                if CODE_MARK.match(line):
                    in_code = not in_code
                elif not in_code:  # code examples are never changed
                    cleaned = clean_line(line)
                    if cleaned != line:
                        line = cleaned.rstrip()
                        if not line:
                            continue
                part.append(f"{number}: {line}")
        parts.append("\n".join(part))
    return "\n\n".join(parts) + f"\n\nQuestion: {question}"
