# Kubernetes docs assistant

Ask a question about Kubernetes and get an answer from the official docs, with exact quotes that prove it. It covers versions 1.38, 1.37, 1.36 and 1.35. If the docs don't have the answer, it says so.

## Run it

1. Install [uv](https://docs.astral.sh/uv/).
2. Make a file called `.env` in this folder:

```
PINECONE_API_KEY=...
CEREBRAS_API_KEY=...
NVIDIA_API_KEY=...
```

3. Ask:

```
./ask "How big can a ConfigMap be?"
```

| Command | Model | Keys |
|---|---|---|
| `./ask` | Part 2: Inkling 2 Small | Pinecone, Cerebras |
| `./ask --part1` | Part 1: Sonnet 5.6 | Pinecone, and [Claude Code](https://claude.com/claude-code) signed in |
| `./ask --backup` | Backup: Nemotron 3.5 Super | Pinecone, NVIDIA |

Where to get the keys:

- **Pinecone:** the passages are in my Pinecone index, so a key from your own account will not find them. I will send you a key by email.
- **NVIDIA:** free. Make a key at [build.nvidia.com](https://build.nvidia.com).
- **Cerebras:** new accounts get free trial credit. Make a key at [cloud.cerebras.ai](https://cloud.cerebras.ai). The free limit is about 190 questions a day.

If you have no Cerebras key, or the limit is reached, use `--backup`. It needs only the Pinecone and NVIDIA keys.

## How it works

1. The docs are split into passages, one for each section, and stored in Pinecone.
2. For each question, the search finds the 8 closest passages. If you name a version, it looks only in that one.
3. The model writes the answer and says which lines prove it.
4. The code copies those lines from the docs, so the model can't change a quote.

## Results

| | Right of 70 | p95 | Cost per question (USD) |
|---|---|---|---|
| Part 1 | 59 to 62 | 10.1 to 10.3 s | 0.0169 |
| Part 2 | 59 to 61 | 2.5 s | 0.0024 |

All runs are in [experiments.md](experiments.md). The questions and saved answers are in `eval/`.

## The docs

The docs in `data/` are from [kubernetes/website](https://github.com/kubernetes/website), by the Kubernetes Authors ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). 1.38 has no release branch yet, so it comes from `main`. The exact commits are in `scripts/get_docs.sh`.
