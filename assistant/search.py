"""Find the passages in Pinecone that best match a question."""

import os
import re

from dotenv import load_dotenv
from pinecone import Pinecone

from assistant.passages import ROOT, VERSIONS
from assistant.upload import INDEX, NAMESPACE


def open_index():
    """Connect to our Pinecone index."""
    load_dotenv(ROOT / ".env")
    return Pinecone(api_key=os.environ["PINECONE_API_KEY"]).index(name=INDEX)


def versions_in(question):
    """Return the versions a question names: "I am on 1.36" gives ["1.36"]."""
    # The number must not be part of a longer one, such as 1.365 or 11.36.
    return [v for v in VERSIONS if re.search(rf"(?<!\d){re.escape(v)}(?!\d)", question)]


def versions_to_search(question):
    """Return the versions the question names, or all four if it names none."""
    return versions_in(question) or VERSIONS


def search(index, question, top_k, versions):
    """Return the top_k passages closest in meaning to the question, best first.

    It searches only the docs of the given versions, such as ["1.38"]. The same passage can
    be in other versions too. Those places are left out, so we never quote them by mistake.
    """
    reply = index.documents.search(
        namespace=NAMESPACE,
        top_k=top_k,
        score_by=[{"type": "embed", "fields": ["chunk_text"], "query": question}],
        include_fields=["chunk_text", "title", "places"],
        filter={"versions": {"$in": versions}},
    )
    return [
        {
            "score": m.score,
            "title": m.title,
            "text": m.chunk_text,
            "places": [place for place in m.places if place.split("|")[0] in versions],
        }
        for m in reply.matches
    ]
