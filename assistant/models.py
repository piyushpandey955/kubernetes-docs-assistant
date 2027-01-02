"""The models that write the answers, with their prompts and prices.

Part 1 is Sonnet 5.6. We call it through Claude Code, so you need to be signed in there.
Part 1 cheap is the same model with the same prompt, but it thinks less and reads less.
Part 2 is Inkling 2 Small, an open-weights model on Cerebras. It is still a preview there, so
we keep a backup: Nemotron 3.5 Super, also open-weights, on NVIDIA's free service.
"""

import json
import os
import subprocess
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache, partial

from httpx import HTTPError
from langchain_openai import ChatOpenAI
from openai import OpenAIError

from assistant.search import read_key

SONNET = "claude-sonnet-5-6"
SONNET_TIMEOUT = 120  # seconds, it thinks before it answers
RULES_TOKENS = 562  # the length of the Part 1 prompt without the passages and the question
CLAUDE_CODE_TOKENS = 940  # Claude Code adds about this much text of its own, measured without ours

TIMEOUT = 20  # seconds to wait when Inkling or Super sends nothing

INKLING = "inkling-2-small"
INKLING_HOST = "https://api.cerebras.ai/v1"
INKLING_MAX_TOKENS = 3000  # the longest reply we allow, with its thinking

SUPER = "nvidia/nemotron-3.5-super-vl-120b-a12b"
SUPER_HOST = "https://integrate.api.nvidia.com/v1"
SUPER_MAX_TOKENS = 600  # the longest reply we allow


class ModelError(Exception):
    """The model could not be reached, or it sent an error."""


def make_rules(length, last_check=""):
    """Write the prompt. Both parts have the same rules, except for these two places."""
    return f"""You answer questions about Kubernetes, using only the passages from the official docs
that you are given. Never use your own knowledge.

Each passage has a name such as P1, the Kubernetes versions it belongs to, and numbered lines.

How to answer:
{length}
- If the question names a version, answer for that version.
- If it names no version, answer for 1.38 first. Then say what is different in older versions, but
  only if the passages show a difference.
- If something changed, say in which version it changed and what is true before and after it, so
  that no version is left out. Say only what the passages show.
- If you see no difference between versions, don't write that they are the same.
- The quotes alone must prove the answer to someone who can't see the passages. Every command,
  setting, number and version in the answer must be in a quote. If you say a feature is on or off,
  quote the lines that show it. For each quote, give the passage and the fewest lines that do this.
  Use more than one quote if you need to.
- If versions differ, quote a passage for each version you talk about. If they don't, prefer a
  passage that belongs to 1.38.
- If the passages answer only a part of the question, answer that part and say what is missing.
- If the question is how to do something with a certain product, and the passages show how to do it
  but don't name the product, give those steps and say that the docs don't mention the product.
- If the passages don't answer the question, or it is about a version you have no passages for,
  set "found" to false, "answer" to "" and "quotes" to [].
{last_check}
Reply with only this JSON:
{{"found": true, "answer": "...", "quotes": [{{"passage": "P1", "from_line": 12, "to_line": 13}}]}}"""


PART1_RULES = make_rules(
    "- Give the direct answer first. Keep it short: one to three sentences, or the command."
)

# Smaller models left out details that Sonnet gave, so they get clearer rules about them.
PART2_RULES = make_rules(
    """- Give the direct answer first. Keep it short, four sentences at most, but don't leave out a
  condition or limit that the passages give.
- If the answer is a setting, field or command, write its exact name.
- If the passages show a general rule and one example of it, give the general rule first.""",
    "- Before you reply, check that every fact in the answer has a quote that proves it.\n",
)


def ask_sonnet(messages, effort="high"):
    """Ask Sonnet through Claude Code. Return the reply, the tokens used and the time."""
    (_, rules), (_, text), *second_try = messages
    for role, part in second_try:
        text += ("\n\nYour last reply was:\n" if role == "ai" else "\n\n") + part
    command = ["claude", "-p", "--model", SONNET, "--effort", effort, "--system-prompt", rules]
    # No tools, no settings and no memory: it only sees our prompt.
    command += ["--tools", "", "--setting-sources", "", "--strict-mcp-config"]
    command += ["--no-session-persistence", "--output-format", "json"]
    # Without an API key it uses the plan you are signed in to, so it never bills a key.
    env = {name: value for name, value in os.environ.items() if name != "ANTHROPIC_API_KEY"}

    started = time.perf_counter()
    try:
        with tempfile.TemporaryDirectory() as empty_folder:
            done = subprocess.run(
                command,
                input=text,
                capture_output=True,
                text=True,
                timeout=SONNET_TIMEOUT,
                cwd=empty_folder,
                env=env,
            )
        reply = json.loads(done.stdout)
    except FileNotFoundError as error:
        raise ModelError("Part 1 needs Claude Code. Install it and sign in first.") from error
    except subprocess.TimeoutExpired as error:
        raise ModelError(f"Claude Code sent nothing for {SONNET_TIMEOUT} seconds") from error
    except json.JSONDecodeError as error:
        raise ModelError(f"Claude Code failed: {done.stderr.strip()[:200]}") from error
    if reply["is_error"]:
        raise ModelError(f"Claude Code failed: {str(reply.get('result'))[:200]}")

    used = reply["usage"]
    model_time = reply["duration_api_ms"] / 1000
    return reply["result"], {
        "model": model_time,
        # Claude Code needs time to start. A live system would not, so we leave it out.
        "left_out": time.perf_counter() - started - model_time,
        "tokens_in": used["input_tokens"]
        + used["cache_creation_input_tokens"]
        + used["cache_read_input_tokens"]
        - CLAUDE_CODE_TOKENS,
        # Claude Code keeps the prompt for an hour, so the rules are read from the cache. In a test
        # run it may also keep the question. A live system would not, so we count only the rules.
        "tokens_cached": min(used["cache_read_input_tokens"], RULES_TOKENS),
        "tokens_out": used["output_tokens"],
    }


@cache
def open_inkling():
    """Connect to Inkling once, and use the same connection for every question."""
    return ChatOpenAI(
        model=INKLING,
        base_url=INKLING_HOST,
        api_key=read_key("CEREBRAS_API_KEY"),
        temperature=0,
        timeout=TIMEOUT,
        max_retries=0,  # no hidden tries, we count our own
        stream_usage=True,  # also tell us how many tokens we used
        extra_body={
            "max_completion_tokens": INKLING_MAX_TOKENS,
            "reasoning_effort": "medium",
        },
    )


@cache
def open_super():
    """Connect to Super once, and use the same connection for every question."""
    return ChatOpenAI(
        model=SUPER,
        base_url=SUPER_HOST,
        api_key=read_key("NVIDIA_API_KEY"),
        temperature=0,
        timeout=TIMEOUT,
        max_retries=0,
        stream_usage=True,
        extra_body={
            "max_tokens": SUPER_MAX_TOKENS,
            "chat_template_kwargs": {"enable_thinking": False},
        },
    )


def ask_open_model(connect, messages):
    """Ask Inkling or Super. Return the reply, the tokens used and the time."""
    model = connect()
    started = time.perf_counter()
    first_word = None
    reply = None
    try:
        for piece in model.stream(messages):
            if first_word is None and piece.content:
                first_word = time.perf_counter()
            reply = piece if reply is None else reply + piece
    except (OpenAIError, HTTPError) as error:
        raise ModelError(f"{model.model_name}: {error}") from error
    if reply is None:
        raise ModelError(f"{model.model_name}: the reply is empty")
    ended = time.perf_counter()
    used = reply.usage_metadata or {}
    return reply.content, {
        "model": ended - started,
        "first_word": (first_word or ended) - started,  # how long until it starts to write
        "tokens_in": used.get("input_tokens", 0),
        "tokens_out": used.get("output_tokens", 0),
    }


@dataclass(frozen=True)
class Part:
    """One version of the assistant: a model, its prompt and its price."""

    model: str
    rules: str
    ask: Callable
    price_in: float  # dollars for 1 million tokens
    price_out: float
    pause: int = 2  # seconds between two questions in a test run, to stay inside the free limits
    best_paragraphs: bool = False  # send only the best paragraphs, and not the whole passages
    price_cached: float | None = None  # for the rules, None if we don't count the cache
    price_reranker: float = 0  # dollars for one question


# We used a plan we already had and free credit. These are the public prices, to show what a live
# system would cost: Sonnet from Anthropic, Inkling from Cerebras, Super from OpenRouter
# (December 2026).
PARTS = {
    "1": Part(f"{SONNET}, high effort", PART1_RULES, ask_sonnet, 2.00, 10.00),
    "1-cheap": Part(
        f"{SONNET}, low effort",
        PART1_RULES,
        partial(ask_sonnet, effort="low"),
        2.00,
        10.00,
        best_paragraphs=True,
        price_cached=0.10,
        price_reranker=0.00038,  # one small GPU server at 1 million questions a month, an estimate
    ),
    "2": Part(
        f"{INKLING}, medium effort", PART2_RULES, partial(ask_open_model, open_inkling), 0.19, 1.50, 14
    ),
    "backup": Part(SUPER, PART2_RULES, partial(ask_open_model, open_super), 0.15, 0.47),
}
