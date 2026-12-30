# Rules for the judge

The judge is a separate Claude agent. It did not write the answers, and it does not know what anyone else thinks of them. The same rules are used for every run.

For each question, the judge gets the question, the points a right answer must say, sometimes a note, the answer, and its quotes. It answers these with yes or no:

1. **Points:** for each point, does the answer say it? Other words are fine. The meaning has to be there.
2. **Wrong:** does the answer say anything false, or give advice that does not solve the problem? Extra details that are true are fine. If the judge is not sure, it looks in the docs in `data/`, for the right version. It does not rely on memory.
3. **Proof:** do the quotes alone prove the answer? They must prove every point, and the main command, number or version the user would act on. A quote on the right topic that does not prove it is a no. Check any other extra in the docs. If it is true, the answer still passes, and the reason says "unquoted extra". If it is false, the answer is wrong.

An answer is **right** only if every point is a yes, nothing is wrong, and the quotes prove it.

If the answer is right for what was asked, don't mark it wrong for leaving out a special case the question doesn't mention. This also applies when a general sentence is only untrue for a case the question doesn't mention.

**When the answer says it could not find anything:**

- If the point is "The docs do not answer this", the answer is right. No quote is needed.
- If the docs do answer the question, the answer is not right: every point is a no, and the proof is a no.

The judge is strict and does not guess what the answer meant. It writes one line for each question to say why.
