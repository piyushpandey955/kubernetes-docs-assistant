# Experiment log

Each row is a test that helped me decide something. Tests that failed or gave a bad result are here too.

**Types of run**

- **Search only:** does the search find the passage that holds the answer? No model writes an answer.
- **Model only:** the model gets the right passage and writes the answer. The search is not tested.
- **Full:** question in, answer and quotes out. Only these runs count for the Part 1 and Part 2 numbers.

**How to read the numbers**

- **Cost** is per question and only covers the model, at the public price of a paid host (OpenRouter, 28 December 2026). I used free services, so I paid $0 so far. "Not priced" means I have no price yet. The full runs will include the search cost too.
- **p95** needs many timings. The first runs have only 3 to 17 questions, so I give the slowest one instead and mark it with *.
- **Quality** of model runs: an answer counts as right if its main point is right. A plain "No" was enough here, so the final grading has to be stricter. A "good quote" means that at least one quote matches, or is part of, the quote I had picked for that question. Broken JSON counts as no quote.

## Early checks

Small, quick tests to choose what to try. They are too small to prove that one option is better than another. The main experiments will all use the same fixed set of questions and the same scoring.

| # | Date | Type | What I tried | Questions | Cost | Median | p95 | Quality | What I decided |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 28 Dec | Model only | Qwen3.5 4B on my Mac (M1, 8 GB), about 3,300 tokens of text | 3 test questions | own Mac, not priced | 50.8 s | 53.8 s* | 2 of 3 right | Too slow, stopped after 3 questions. Try less text |
| 2 | 28 Dec | Model only | Same model, about 1,900 tokens | 8 test questions | own Mac, not priced | 28.4 s | 40.0 s* | 6 of 8 right | Faster, but still too slow for a live chat. Use a hosted model first, come back to local ones later |
| 3 | 28 Dec | Search only | NVIDIA's hosted embedding models (Nemotron 3.5 Embed 1B and 8B) | - | - | - | - | **Failed**, the service was down | Look for another embedding model |
| 4 | 28 Dec | Search only | Harrier 270M embeddings on my Mac, 200 passages | 17 test questions | not priced | 0.03 s | 1.55 s* | Right passage first in 13 of 17, in the top 3 in 17 of 17 | Good and fast. Compare it with a hosted one |
| 5 | 28 Dec | Model only | Nemotron 3.5 Super 120B on NVIDIA, about 1,900 tokens | Same 8 as run 2 | $0.00031 | 0.93 s | 3.78 s* | 8 of 8 right, 8 good quotes | Use it for Part 1 |
| 6 | 28 Dec | Model only | Qwen4 35B on NVIDIA, same questions and text | Same 8 as run 2 | $0.00005 | 2.52 s | 11.3 s* | 8 of 8 right, 8 good quotes | 6 times cheaper but slower. Try it in Part 2 |
| 7 | 28 Dec | Model only | Nemotron 3.5 Lightning 30B on NVIDIA, same questions and text | Same 8 as run 2 | $0.00010 | 1.36 s | 2.36 s* | 6 of 8 right, 2 good quotes | Dropped. It broke the JSON in 5 of 8 answers |
| 8 | 29 Dec | Search only | Pinecone's llama-text-embed-v2 embeddings, same 200 passages as run 4 | Same 17 as run 4 | not priced | 0.41 s | 0.63 s* | Right passage first in 14 of 17, in the top 3 in 17 of 17 | Use it. About as good as Harrier, and Pinecone runs it for me |
| 9 | 29 Dec | Search only | Embedding sizes 2048, 1024, 768, 512 and 384, same model and passages | Same 17 as run 4 | not priced | - | - | Right passage first in 14, 14, 15, 14 and 16 of 17. Top 3 in 17 of 17 for all | No clear difference. Picked 1024 as the middle |
| 10 | 29 Dec | Search only | Six harder questions on 200 other passages, Pinecone against Harrier | 6 new, harder ones | not priced | - | - | Pinecone ranked the right section higher in 3, Harrier in 1, equal in 2 | Keep Pinecone. Three passages may be too few, so test 3, 5, 8 and 12 |

## Main experiments

All of these use the same fixed set of questions and the same scoring. For search only runs, that is the 39 tune questions that have an answer in the docs. A question counts as found when the passages prove every part of its answer.

For full runs, an answer is right only if it is right and its quotes prove it. A separate Claude agent judges every answer with the rules in `eval/judge.md`, and I review the ones it marks wrong.

| # | Date | Type | What I tried | Questions | Cost | Median | p95 | Quality | What I decided |
|---|---|---|---|---|---|---|---|---|---|
| 11 | 29 Dec | Search only | All 23,579 passages. Search all four versions when the question names none | 39 | not priced | 0.32 s | 0.79 s* | Found with 3, 5, 8 and 12 passages: 31, 32, 34 and 34 of 39 | **Search all four versions when the question names none**, so the answer can also say what was different in older versions. If it names a version, search only that one. Send 8 passages: 12 send about 50% more text and find no more full answers |
| 12 | 29 Dec | Search only | Same, but search only 1.38 when the question names none | Same 39 | not priced | 0.31 s | 0.42 s* | Found with 3, 5, 8 and 12 passages: 30, 32, 33 and 33 of 39 | Not used. Almost the same score, but it can miss what was different in older versions |
| 13 | 29 Dec | Full | First full run: 8 passages, Nemotron 3.5 Super 120B | 42 | $0.00064, model only | 2.65 s | 6.66 s | 33 of 42 right. The judge said 32, and I changed one after review | Use this as the starting point. Fix one thing at a time, starting with the search, because it missed a needed page in 4 of the 9 wrong answers |

## Notes

- **Run 4:** the 1.55 s is far above the median of 0.03 s, probably because the model was still warming up.
- **Runs 4, 8 and 9** are easy tests: 200 passages, not all 23,579. The times are for turning the question into an embedding only.
- **Counting tokens (29 December):** Pinecone's embedding service counts a short text almost like a long one when both are sent in one request. Nine short texts and one long one hold 756 tokens, but it counted 4,480. Because of that, I sorted the passages by length before uploading. The upload uses a different Pinecone service and took about 5.9 million tokens. I did not try it unsorted, so I can't say how much the sorting saved.
