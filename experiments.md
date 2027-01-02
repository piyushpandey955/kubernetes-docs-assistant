# Experiment log

## Final setup

| | Model | Right of 70 | p95 | Cost per question (USD) | Cost per month at 1 million questions (USD) |
|---|---|---|---|---|---|
| Part 1 | Sonnet 5.6 | 59 to 62 | 10.1 to 10.3 s | 0.0169 | 17,000 |
| **Part 2** | **Inkling 2 Small, open weights** | **59 to 61** | **2.5 s** | **0.0024** | **2,470** |
| Backup for Part 2 | Nemotron 3.5 Super, open weights | 55 to 57 | 6.1 to 6.7 s | 0.0007 | 730 |

I spent $0. I used free services and plans I already had. The monthly cost is an estimate and includes 50 dollars for the search.

## Part 1 with the same model (31 December to 2 January)

After the first version I was asked how I would reach the cost and speed targets without changing the model. So the model (Sonnet 5.6) and the Part 1 prompt stay fixed, and I change only what is around them.

| | Part 1 | Now | Target |
|---|---|---|---|
| Cost per question (USD) | 0.0170 | 0.0060, 65% less (55% with a paid reranker, see below) | 0.0034 |
| p95 | 10.1 s | 5.2 s (5.2 to 5.8 s in four close runs) | 5.05 s |
| Right of 70 | 59 to 62 | 59 to 61 | not worse |

Both targets are still missed. The setup now: low effort, only the best paragraphs of the 8 passages, cleaned text, and the rules read from the cache. It is not in the code of this repo yet.

Part of the time saved is not from these changes: the search took 1.3 s in the Part 1 run and about 0.4 s in the new ones. With the same search time, Part 1 would have a p95 of 9.2 s.

## How to read the runs

- **Questions:** there are 70, and 20 of them are real questions from Stack Overflow. I used 42 to improve things. For the other 28, I looked only at the totals until row 42 was done.
- **Quality:** from row 13 on, an answer is right only if its quotes prove it. A separate Claude agent judged the answers without knowing which model wrote them. In rows 1 to 10 it was enough if the main point was right.
- **Luck:** the same setup gets a slightly different score each time, so a gap of 2 or 3 answers proves nothing.
- **Cost** is for one question, at the public price of the model.
- **p95:** a * means there were too few questions, so it is the slowest one.
- **Times:** Claude and GPT ran through their own apps, and the time the app needs to start is left out. Rows 18, 24 to 27 and 46 ran 3 questions at once, so they can be a little slow.
- **Rows 53 to 60:** the cost includes the reranker on one small GPU server, 0.0004 dollars a question. That price is an estimate, and I have not measured the reranker on such a server. With Pinecone's paid reranker it is 0.0016 dollars more, so row 59 would be 0.0076 (55% less). In row 59 the cached rules cost 0.10 dollars per million tokens in place of 2.

## Runs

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
| 11 | 29 Dec | Search only | All 23,579 passages. Search all four versions when the question names none | 39 | not priced | 0.32 s | 0.79 s* | Found with 3, 5, 8 and 12 passages: 31, 32, 34 and 34 of 39 | **Search all four versions when the question names none**, so the answer can also say what was different in older versions. If it names a version, search only that one. Send 8 passages: 12 send about 50% more text and find no more full answers |
| 12 | 29 Dec | Search only | Same, but search only 1.38 when the question names none | Same 39 | not priced | 0.31 s | 0.42 s* | Found with 3, 5, 8 and 12 passages: 30, 32, 33 and 33 of 39 | Not used. Almost the same score, but it can miss what was different in older versions |
| 13 | 29 Dec | Full | First full run: 8 passages, Nemotron 3.5 Super 120B | 42 | $0.00064, model only | 2.65 s | 6.66 s | 33 of 42 right. The judge said 32, and I changed one after review. Later I made two judge rules a little less strict, and the same run got 34. All later runs use the new rules | Use this as the starting point. Fix one thing at a time, starting with the search, because it missed a needed page in 4 of the 9 wrong answers |
| 14 | 29 Dec | Search only | Pinecone's keyword search (BM25), alone and joined with the meaning search. 8 passages | Same 39 | not priced | 0.31 s | 0.41 s* | Joined 28 of 39, keywords alone 24, meaning alone 34. One lost question was a gap in my answer key, so 29 is fairer | **Failed, dropped.** It fixed no question and lost five. People ask "how big", but the docs say "cannot exceed 1 MiB" |
| 15 | 29 Dec | Search only | My own BM25, to control the weights: Kubernetes words such as ConfigMap count 10 times more, joined with meaning by score (meaning 80%). 8 passages | Same 39 | not priced | - | - | Joined 34 of 39, meaning alone 34. With normal weights 32 | **Not used.** Better than normal BM25, but only as good as meaning alone, with more code and a second search |
| 16 | 29 Dec | Search only | Reranker BGE v2 m3 on Pinecone: sort the best 50 passages again and keep 8. API reference pages left out | 39 | not priced | 1.19 s | 4.43 s* | Found 35 of 39, against 34 without it | Not used. Only one more question, and the search takes over three times as long |
| 17 | 29 Dec | Search only | Search each part of an "X vs Y" question on its own | 39 | not priced | 0.33 s | 2.44 s* | Found 35 of 39. Fixed two questions, broke one | Not used. A gain of one question is too small, and it broke one that worked |
| 18 | 29 Dec | Full | Nemotron 3.5 Super with full thinking | 42 | $0.0014 | 22.5 s | 67.7 s | 36 of 42 | Far too slow. Keep thinking off for this model |
| 19 | 29 Dec | Full | Super, thinking off, stricter prompt: better quotes, cover every version | 42 | $0.0006 | 2.82 s | 5.07 s | 36 of 42 | A little better than the first prompt (34), but that can be luck. Run it again |
| 20 | 29 Dec | Full | Same as row 19, second time | 42 | $0.0006 | 2.67 s | 6.25 s | 35 of 42 | Kept. The gain is small, but its quotes prove more of the answer. **This is the Part 1 prompt** |
| 21 | 29 Dec | Full | Same prompt, all questions for the first time | 70 | $0.0006 | 2.90 s | 5.71 s | 52 of 70 (visible 32, hidden 20). 48 to 52 when judged again | Not good enough for the best version, so try stronger models |
| 22 | 29 Dec | Full | Same prompt, but search only 1.38 when the question names no version | 42 | $0.0006 | 2.37 s | 4.94 s | 34 of 42. Row 19 got 37 from the same judge | Keep searching all four versions |
| 23 | 29 Dec | Full | Same as row 22, second time | 42 | $0.0006 | 2.70 s | 6.34 s | 35 of 42 | Same decision |
| 24 | 29 Dec | Full | **Sonnet 5.6**, high effort | 70 | $0.0173 | 5.81 s | 9.85 s | 63 of 70 (visible 39, hidden 24) | **Use it for Part 1, in place of Super.** 63 right against 52 for Super (row 21), and nothing false |
| 25 | 29 Dec | Full | Opus 5.6, high effort | 70 | $0.0258 | 3.53 s | 6.72 s | 62 of 70 (visible 39, hidden 23) | Not used. Costs about 50% more than Sonnet and is not better |
| 26 | 29 Dec | Full | GPT-6.2 Sol | 70 | about $0.009 | about 7.3 s | about 11.6 s | 61 of 70 (visible 39, hidden 22) | Not used. Cheaper than Sonnet, but slower, and its score was a little lower |
| 27 | 29 Dec | Full | Haiku 5.5, high effort | 70 | $0.0014 | 9.44 s | 15.1 s | 60 of 70 (visible 38, hidden 22) | Too slow for Part 2. It thinks for too long |
| 28 | 29 Dec | Full | gpt-oss-120b (open weights) on Groq, medium thinking | 42 | $0.0014 | 2.29 s | 2.80 s | 35 of 42 | First model inside both Part 2 limits. But Groq's free limit is too small for all 70 |
| 29 | 30 Dec | Full | Super with a new prompt for Part 2: exact names, up to four sentences, check that every fact has a quote | 70 | $0.0007 | 2.69 s | 4.62 s | 59 of 70 (visible 36, hidden 23). 57 to 59 when judged again | The prompt helps a lot: row 21 got 51 from the same judges. Run it again |
| 30 | 30 Dec | Full | Same as row 29, second time | 70 | $0.0007 | 2.9 s | 6.61 s | 57 of 70 (visible 35, hidden 22) | **This became the Part 2 prompt** |
| 31 | 30 Dec | Search only | Super first writes two searches in the words of the docs. At most 2 API reference pages, 10 passages | 39 | not priced | adds 0.64 s | - | Found 37 of 39, against 34 without it | The best search result so far, so test it in full runs |
| 32 | 30 Dec | Full | Super with those two extra searches | 70 | $0.0008 | 3.85 s | 7.29 s | 59 of 70 (visible 35, hidden 24), 5 false answers | Run it again |
| 33 | 30 Dec | Full | Same as row 32, second time | 70 | $0.0008 | 4.10 s | 6.84 s | 62 of 70 (visible 38, hidden 24), 6 false answers | Not used with Super. More right answers, but too slow, and false answers went up from 2 and 4 to 5 and 6 |
| 34 | 30 Dec | Full | GPT-6 Luna, low effort | 70 | $0.0004 | 6.32 s | 9.25 s | 55 of 70 (visible 34, hidden 21) | Too slow, and below Super |
| 35 | 30 Dec | Full | Gemini 3.1 Flash-Lite, minimal thinking | 70 | $0.0012 | 2.64 s | 20.2 s | 51 of 70 (visible 33, hidden 18) | Not accurate enough. Two questions timed out and had to be asked again. Without them p95 is 4.16 s |
| 36 | 30 Dec | Full | **Part 1, final setup:** Sonnet 5.6, high effort | 70 | $0.0170 | 6.41 s | 10.1 s | 59 of 70 (visible 38, hidden 21). 59 to 62 when judged again | **These are the Part 1 numbers.** So Part 2 may cost at most 0.0034 dollars and its p95 may be 5.05 s |
| 37 | 30 Dec | Full | Same as row 36, second time | 70 | $0.0169 | 6.73 s | 10.3 s | 61 of 70 (visible 39, hidden 22) | Same decision |
| 38 | 30 Dec | Full | Super as Part 2, final setup | 70 | $0.0007 | 2.58 s | 6.72 s | 55 of 70 (visible 35, hidden 20) | **Missed the speed target and lost quality** |
| 39 | 30 Dec | Full | Same as row 38, second time | 70 | $0.0007 | 2.59 s | 6.07 s | 57 of 70 (visible 36, hidden 21) | Missed again. Most slow answers were the free host writing slowly. Now only the backup |
| 40 | 30 Dec | Full | gpt-oss-120b on Cerebras, medium thinking, Part 2 prompt | 70 | $0.0016 | 1.15 s | 1.46 s | 51 of 70 (visible 32, hidden 19) | Fastest of all, but not used: it lost 10 answers against row 36 with the same judges |
| 41 | 30 Dec | Full | **Inkling 2 Small** (open weights) on Cerebras, medium thinking, Part 2 prompt | 70 | $0.0024 | 1.67 s | 2.50 s | 59 of 70 (visible 39, hidden 20). 61 when judged again | **Use it for Part 2.** Inside both limits, and close to Part 1 in quality. Only one run, because the free credit has a daily limit |
| 42 | 30 Dec | Full | Inkling 2 Small, high thinking | 63 of 70, then the daily limit was used up | $0.0035 | 2.18 s | 3.89 s | 57 of 63. Medium got 56 on the same 63 | Not used. Over the cost limit, for one more right answer |
| 43 | 30 Dec | Search only | Smaller passages, at most 1,000 or 500 characters. Only the 7 questions that Inkling missed because of the search | 7 | not priced | - | - | None of the 7 would get everything it needs into the 8 passages we send | Smaller passages don't fix these. Check if they help or hurt the other questions |
| 44 | 30 Dec | Search only | Passages of at most 2,000, 1,000 and 500 characters, with Harrier on my Mac. For each question I kept the 100 passages that compete most with the right one, so not all the docs | 65 | own Mac, not priced | - | - | With 8 passages: found 43, 39 and 33 of 65. With about the same amount of text: 43, 44 and 45 | **Keep 2,000 characters.** Smaller ones are worse with 8 passages, and about the same when the model gets the same amount of text |
| 45 | 30 Dec | Full | Inkling 2 Small first writes two searches, then answers. Same 7 questions | 7, of which 3 answered | $0.0019 | 3.2 s | 4.8 s* | Search found everything for 3 of 7. Those 3 answers were wrong before and are right now. An earlier version of the prompt, with 10 passages, also found 3 of 7, but not the same 3 | **Not in the final version, but the best next step.** I could not check on all 70 that it breaks nothing, because the daily limit was used up |
| 46 | 30 Dec | Full | Sonnet 5.6 with the Part 2 prompt, to see how much the prompt matters | 70 | $0.0193 | 7.13 s | 11.1 s | 60 of 70 (visible 38, hidden 22). The same judges gave row 36 62 and row 41 60 | **Keep the Part 1 prompt for Sonnet.** The Part 2 prompt does not make it better, so Inkling does not keep up only because of its prompt |
| 47 | 30 Dec | Search only | 20 exact flags, setting names and error messages from the docs, picked at random. With and without keyword search, 8 passages | 20 new ones | not priced | - | - | Found 18 of 20. Joined with keyword search: also 18 when asked as a question, and 20 with only the exact term | **Keep the search as it is.** It handles most exact terms. Keyword search helps a little here but lost five normal questions in row 14, so next I would use it only for exact terms |
| 48 | 30 Dec | Search only | Reranker BGE v2 m3 again, on the 20 exact terms from row 47 and on 4 hidden questions that the search missed. Best 50 passages, 8 kept | 24 | 0.002 dollars for the reranker | adds 1.05 s | adds 1.79 s* | Exact terms: 19 of 20, against 18 without it. Fixed 1 of the 4 missed questions. Broke none | **Still not used.** It helps a little, but Part 2 would cost about 0.0044 dollars a question, over the limit of 0.0034 dollars |
| 49 | 31 Dec | Full | Sonnet 5.6 with medium effort, Part 1 prompt | 70 | $0.0133 | 3.54 s | 5.53 s | 63 of 70 (visible 39, hidden 24) | **Less effort works.** About half the written tokens, no loss. Try low |
| 50 | 31 Dec | Full | Same, with a shorter prompt: the rules that say similar things are merged | 70 | $0.0135 | 3.81 s | 6.10 s | 61 of 70 (visible 39, hidden 22) | **Dropped.** It reads 123 tokens less but writes 40 more. All later runs use the Part 1 prompt |
| 51 | 31 Dec | Full | Medium effort with 5 passages in place of 8 | 70 | $0.0103 | 3.77 s | 5.96 s | 58 of 70 (visible 35, hidden 23) | **Dropped.** Lost 5 answers. Many answers quote something from passages 6 to 8 |
| 52 | 31 Dec | Full | Low effort, 8 passages | 70 | $0.0126 | 3.08 s | 5.49 s | 62 of 70 (visible 39, hidden 23). 60 in a second run | **Use low effort.** The second run had a p95 of 4.83 s, but its prompts were still in the cache, so I don't count that time |
| 53 | 31 Dec | Full | Split the 8 passages into paragraphs, score each with the reranker BGE v2 m3, and send only the best ones, up to 4,750 characters | 70 | $0.0086 | 3.60 s | 5.52 s | 61 of 70 (visible 38, hidden 23) | **Use it, the biggest step.** Answers quote only 6 to 7% of the text I sent before |
| 54 | 31 Dec | Full | Score joined with the search order, up to 3,900 characters | 70 | $0.0080 | 3.67 s | 5.95 s | 58 of 70 (visible 37, hidden 21) | **Dropped.** A little cheaper, but lost 3 answers |
| 55 | 31 Dec | Full | Row 53, with link addresses and website codes taken out of the text | 70 | $0.0084 | - | - | 59 of 70 (visible 36, hidden 23). 60 when judged again | Run it again. My Mac went to sleep during the run, so the times are not usable |
| 56 | 1 Jan | Full | Same as row 55, second time | 70 | $0.0083 | 3.75 s | 5.31 s | 62 of 70 (visible 39, hidden 23) | **Use it.** Half the cost of Part 1, with answers as good |
| 57 | 2 Jan | Full | Row 56, and leave out paragraphs with a score under 0.1. The best 3 always stay | 70 | $0.0071 | 3.52 s | 5.20 s | 60 of 70 (visible 38, hidden 22). 59 when judged again | **Use it.** One question is really lost, because the paragraph it needs has a low score |
| 58 | 2 Jan | Full | The reranker also reads the section headings, and the limit is 0.3 | 70 | $0.0068 | 3.34 s | 5.36 s | 57 of 70 (visible 36, hidden 21) | **Dropped.** Two answers were lost because of the higher limit. A check on saved data had said it was safe, so from now on only full runs decide |
| 59 | 2 Jan | Full | Row 57, and the rules in the prompt are read from the cache | 70 | $0.0060 | 3.16 s | 5.12 s | 60 of 70 (visible 36, hidden 24). 61 when judged again | **The best setup with Sonnet so far, 65% less.** For the time use row 57, because here whole prompts were still in the cache |
| 60 | 2 Jan | Full | Shorter way to point to a quote: "P1:12-13" | 70 | $0.0059 | 3.32 s | 5.78 s | 62 of 70 (visible 38, hidden 24) | **Dropped.** I expected a p95 under 5.05 s. But it gave more quotes (2.6 an answer, before 2.1), so nothing got faster |

## Runs that failed or changed nothing

| Date | What I tried | Questions | Cost | p95 | Quality | What happened |
|---|---|---|---|---|---|---|
| 29 Dec | Reranker BGE v2 m3, API reference pages kept | 39 | not priced | 3.68 s* | Found 33 of 39 | Worse than no reranker (34) |
| 29 Dec | Reranker Nemotron 3.5 8B | - | - | - | - | **Failed**, the service was down |
| 29 Dec | Super, cleaned-up prompt | - | - | - | - | **Stopped** before the end. I wanted to review the whole prompt first |
| 29 Dec | Super, cleaned-up prompt after that review | 42 | $0.0007 | 7.04 s | 32 of 42 | Worse, went back to the prompt in row 20 |
| 29 Dec | Inkling 2 Mini, first time | 42 | $0.0002 | 42.3 s | 34 of 42 | Too slow on the free host |
| 29 Dec | Inkling 2 Mini, second time | 42 | $0.0002 | 48.0 s | 34 of 42 | Same |
| 29 Dec | Inkling 2 Mini, all questions | 70 | $0.0002 | 49.5 s | Not judged | Same |
| 29 Dec | Nemotron 3.5 Lightning 30B | 42 | $0.0008 | 10.7 s | Not judged | No answer for 2, a second try for 10 |
| 29 Dec | Nemotron Nano Omni 30B with thinking | 42 | $0.0014 | 95.0 s | Not judged | Far too slow, no answer for 1 |
| 29 Dec | Kimi K3.1 Pro, MiniMax M3.1 Flash, Step 5, GLM 5.3 Flash, Qwen4 35B, Nemotron 3 Ultra and Inkling 2 Small on NVIDIA's free host | 1 each | - | - | - | **Failed.** No reply, not open to my account, or 2 to 3 minutes for one answer |
| 29 Dec | GPT-6 Luna, high effort | 70 | about $0.0005 | about 11.9 s | 54 of 70 | Too slow |
| 29 Dec | Haiku 5.5, medium effort | 70 | $0.0011 | 11.3 s | Not judged | Too slow |
| 29 Dec | Haiku 5.5, low effort | 70 | $0.0010 | 8.83 s | Not judged | Too slow |
| 30 Dec | gpt-oss-120b on Groq, high thinking | 4 | $0.0025 | 6.34 s* | Not judged | One question ran out of tokens while it was still thinking |
| 30 Dec | gpt-oss-120b on Groq, Part 2 prompt | 9 of 42 | $0.0016 | 2.77 s* | Not judged | **Stopped**, the free limit was too small |
| 30 Dec | 12 passages, or fewer API reference pages, without extra searches | 39 | not priced | - | Found 34 of 39 | No gain |
| 30 Dec | gpt-oss-120b on Cerebras, high thinking | 9 of 70 | $0.0022 | 2.66 s* | Not judged | **Stopped**, because Inkling was already better |
| 31 Dec | Search only: the small reranker MiniLM on my Mac, in place of BGE | 39 | not priced | 0.63 s* | Keeps the needed text for 32 of 39, BGE 34 | Worse than BGE on its own |
