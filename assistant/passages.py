"""Split the docs into passages.

A passage is one section of a page. Its text is never changed: we only store
where it starts and ends in the file, so a quote always matches the docs.
The same text in several versions is stored once, with a list of its places.

Run: uv run python -m assistant.passages
"""

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "index" / "passages.jsonl"
VERSIONS = ["1.38", "1.37", "1.36", "1.35"]

MAX_CHARS = 2000  # split sections longer than this
MIN_CHARS = 200  # join sections shorter than this with the next one

# Pages about how to write the docs, not about how to use Kubernetes.
SKIP = ("docs/contribute/", "docs/doc-contributor-tools/", "docs/test.md")

# A heading line: 1 to 6 # signs, then a space, then the heading text.
# "### Time zones" gives "###" (the level) and "Time zones" (the text).
HEADING = re.compile(r"(#{1,6})\s+(.*)")

# A line that opens or closes a code example: ``` or ~~~ (three or more).
CODE_MARK = re.compile(r"\s*(```+|~~~+)")


def read(version, file):
    """Open one docs file and return its text, unchanged."""
    # newline="" keeps the line endings exactly as they are in the docs.
    with open(DATA / version / file, encoding="utf-8", newline="") as f:
        return f.read()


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


def clean_heading(text):
    """Remove website codes from a heading, so only the words are left."""
    text = re.sub(r"\{#.*?\}", "", text)
    text = re.sub(r'\{\{%\s*heading\s+"(.*?)"\s*%\}\}', r"\1", text)
    return text.strip(" #\r\n")


def front_matter_end(lines):
    """Count the lines of the settings block (between two --- lines) at the top of a page."""
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                return i + 1
    return 0


def split_sections(text):
    """Find the sections of a page. A new section starts at every heading.

    Returns (heading path, start, end) for each one. Start and end are
    character positions in the file.
    """
    lines = text.splitlines(keepends=True)
    top = front_matter_end(lines)
    sections, path = [], []
    start = pos = 0
    open_mark = None  # the ``` that opened the code example we are in, or None
    for i, line in enumerate(lines):
        mark = CODE_MARK.match(line)
        if mark and i >= top:
            if open_mark is None:
                open_mark = mark[1]  # a code example starts
            elif mark[1].startswith(open_mark):
                open_mark = None  # the code example ends
        # Inside a code example, a line starting with # is a comment, not a heading.
        heading = HEADING.match(line) if open_mark is None and i >= top else None
        if heading:
            # Close the section before this heading and start a new one here.
            if text[start:pos].strip():
                sections.append((" > ".join(h for _, h in path), start, pos))
            level = len(heading[1])
            path = [p for p in path if p[0] < level] + [(level, clean_heading(heading[2]))]
            start = pos
        pos += len(line)
    if text[start:pos].strip():
        sections.append((" > ".join(h for _, h in path), start, pos))
    return sections


def join_short(sections):
    """Join a section shorter than MIN_CHARS with the one after it."""
    out = []
    for path, start, end in sections:
        if out and out[-1][2] - out[-1][1] < MIN_CHARS:
            old_path, old_start, _ = out.pop()
            path, start = old_path or path, old_start
        out.append((path, start, end))
    return out


def split_long(text, start, end):
    """Cut a section longer than MAX_CHARS, at a blank line if possible, never inside a line."""
    parts = []
    while end - start > MAX_CHARS:
        window = text[start : start + MAX_CHARS]
        cut = max(window.rfind("\n\n") + 2, window.rfind("\r\n\r\n") + 4)
        if cut < MAX_CHARS // 2:
            cut = window.rfind("\n") + 1
        if cut <= 0:  # one very long line
            line_end = text.find("\n", start, end)
            cut = (line_end + 1 if line_end != -1 else end) - start
        parts.append((start, start + cut))
        start += cut
    if text[start:end].strip():
        parts.append((start, end))
    return parts


def page_title(text, file):
    """Get the page title from the settings block, or use the file name."""
    title = re.search(r"^title:\s*(.+?)\s*$", text[:2000], re.M)
    return title[1].strip("\"'") if title else Path(file).name


def section_of_docs(file):
    """Say which part of the docs a file is in: concepts, tasks, reference and so on."""
    parts = file.split("/")[2:]
    if parts[0] != "docs":
        return parts[0]
    if len(parts) > 3 and parts[2] in ("kubernetes-api", "feature-gates"):
        return parts[2]
    return "feature-gates" if "feature-gates" in parts else parts[1]


def search_text(title, path, raw):
    """Make a clean copy of a passage for search only. Quotes never come from this text."""
    t = re.sub(r"<!--.*?-->", " ", raw, flags=re.S)
    t = re.sub(r'\{\{<\s*glossary_tooltip[^>]*?text="(.*?)".*?>\}\}', r"\1", t, flags=re.S)
    t = re.sub(r'\{\{<\s*glossary_tooltip[^>]*?term_id="(.*?)".*?>\}\}', r"\1", t, flags=re.S)
    t = re.sub(r"\{\{[<%]\s*/?\s*(note|warning|caution|tabs|tab|table|comment)\b.*?[>%]\}\}", " ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"</?(table|thead|tbody|tr|td|th|p|br|a|code|em|ul|li|div|span|col|colgroup)\b[^>]*>", " ", t)
    t = re.sub(r"&nbsp;", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    head = title if not path or path == title else f"{title} > {path}"
    return f"{head}\n{t.strip()}"


def build():
    """Split every page of every version and return the list of passages."""
    passages = {}
    for version in VERSIONS:
        for full in sorted((DATA / version / "content/en").rglob("*")):
            if full.suffix not in (".md", ".yaml", ".yml", ".json"):
                continue
            file = full.relative_to(DATA / version).as_posix()
            if file.removeprefix("content/en/").startswith(SKIP):
                continue
            text = read(version, file)
            title = page_title(text, file)
            if full.suffix == ".md" and len(text) > MAX_CHARS:
                sections = join_short(split_sections(text))
            else:
                sections = [("", 0, len(text))]
            for path, start, end in sections:
                for a, b in split_long(text, start, end):
                    raw = text[a:b]
                    key = hashlib.sha256(f"{title}\0{path}\0{raw}".encode()).hexdigest()[:16]
                    row = passages.setdefault(
                        key,
                        {
                            "id": key,
                            "title": title,
                            "heading": path,
                            "section": section_of_docs(file),
                            "places": [],
                            "search_text": search_text(title, path, raw),
                        },
                    )
                    row["places"].append({"version": version, "file": file, "start": a, "end": b})
    return list(passages.values())


def main():
    """Build the passages and save them, one per line."""
    rows = build()
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{len(rows)} passages saved to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
