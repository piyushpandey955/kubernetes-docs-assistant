"""Find the passages in Pinecone that best match a question."""

import os
import re

from dotenv import load_dotenv
from pinecone import Pinecone

from assistant.passages import ROOT, VERSIONS
from assistant.upload import INDEX, NAMESPACE


# Finds a Kubernetes version in a question, such as 1.29 in "in v1.29" or "Kubernetes 1.29".
# The word before it matters, so "Go 1.22" is not one. The end skips amounts such as "1.25 CPU".
ANY_VERSION = re.compile(
    r"(?:^|\b(?:kubernetes|k8s|kubectl|kubelet|cluster|versions?|release|in|on|is|from|to|than"
    r"|since|before|after|and|or|for|with|use|using|running)\s+)v?(1\.\d\d)(?!\d)"
    r"(?!\s*(?:%|v?cpus?\b|cores?\b|[kmgt]i?b?\b|seconds?\b|minutes?\b|hours?\b))",
    re.IGNORECASE,
)


def read_key(name):
    """Get a key from the .env file or the environment."""
    load_dotenv(ROOT / ".env")
    if not os.environ.get(name):
        raise RuntimeError(f"{name} is missing. Put it in the .env file.")
    return os.environ[name]


def open_index():
    """Connect to our Pinecone index."""
    return Pinecone(api_key=read_key("PINECONE_API_KEY")).index(name=INDEX)


def versions_in(question):
    """Return the versions a question names: "I am on 1.36" gives ["1.36"]."""
    # The number must not be part of a longer one, such as 1.365 or 11.36.
    return [v for v in VERSIONS if re.search(rf"(?<!\d){re.escape(v)}(?!\d)", question)]


def only_other_versions(question):
    """Return the versions a question names if we have none of them: "in 1.29" gives ["1.29"]."""
    return [] if versions_in(question) else ANY_VERSION.findall(question)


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
