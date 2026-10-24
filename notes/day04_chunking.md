Exp 1 (recursive + overlap) -> messy. Overlap repeats text across chunk boundaries, so a sentence cut by a stray blank line, like the Tesla Series A one, should now appear whole in at least one chunk.
Exp 2 (clean + recursive + overlap) -> simple and messy. it'll remove citations or unnecessary parts in the source that contains keywords that clouds the hit@5.
Exp 3 (clean + recursive + overlap + different chunk size) -> multi_passage. it'll help multi_passage chunks to gather more context or make the chunks less cloudy.

## Results (Oct 24)

All runs: hybrid retrieval, k=5, vector threshold 0.5, 41 scored questions (1 question = 0.024).

| setup | splitter | size / overlap | cleaned | vector hit@5 | bm25 hit@5 | hybrid hit@5 | hybrid MRR | rank-1 hits | messy | multi_passage | cross_doc |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | character | 800 / 0 | no | 0.78 | 0.56 | 0.78 | 0.60 | 21 | 1/3 | 0/2 | 0/3 |
| recursive | recursive | 800 / 150 | no | 0.80 | 0.56 | **0.80** | 0.64 | 23 | 1/3 | 1/2 | 0/3 |
| recursive_400 | recursive | 400 / 80 | no | 0.78 | 0.59 | 0.73 | **0.68** | **27** | 1/3 | 0/2 | 0/3 |
| recursive_1200 | recursive | 1200 / 200 | no | 0.73 | 0.61 | **0.80** | 0.61 | 19 | 1/3 | 1/2 | 0/3 |
| **clean** | recursive | 800 / 150 | **yes** | 0.80 | 0.59 | **0.80** | 0.66 | 24 | 1/3 | 1/2 | 0/3 |

Note: the first "clean", "clean_400" and "clean_1200" runs were NOT cleaned. `clean_text()` used `\\s`
(literal backslash + s) instead of `\s`, so the regex never matched and the text came back unchanged.
The two size runs were relabelled `recursive_400` / `recursive_1200`; the duplicate "clean" run was deleted.

## What I found

1. **Chunking alone barely moves hit@5.** Best is 0.80 vs 0.78 baseline: one question, under the 0.05 noise rule.
2. **Size is a real trade-off, visible in MRR, not hit@5.**
   - 400: most rank-1 hits (27) and best MRR (0.68), but lost 2 questions (q35 "Who founded Nvidia?", q48 PageRank
     paraphrase). Small chunks rank sharply but split context apart.
   - 1200: gained q23 (the table: the "in billion USD" header now lands in the same chunk as the 2013/2014 rows),
     q33 and q42, but lost q14 and q36, and had the fewest rank-1 hits (19). Big chunks carry context but rank blurrier.
3. **Chunk size interacts with the 0.5 threshold.** Vector search returned nothing / missed 11 times at 1200 vs 8 at 800:
   bigger chunks mix topics, similarity scores drop, and more fall under the threshold. Not a pure chunking effect.
4. **messy (1/3) and cross_doc (0/3) did not move in ANY setup.** These are not chunking problems:
   - messy = the PDF extraction scrambled the text (infobox and captions woven into sentences).
   - cross_doc = one query pulls a top 5 from one company. Needs query decomposition / multi-query
     (Week 2, Day 2) or a larger candidate pool + reranking (Day 6).
5. **Predictions check:** Exp 1 (messy) was wrong: messy stayed 1/3, multi_passage gained instead (q42).
   Exp 3 (bigger chunks help multi_passage) was partly right: 1200 got q42 and the table question, but so did 800/150.

6. **Cleaning (removing Notes/References) improved ranking, not coverage.** Same hit@5 as `recursive` (0.80), but:
   - vector search ranked the right chunk higher on 8 questions and lower on none (vector MRR 0.59 -> 0.64)
   - hybrid improved on 7 questions, got worse on 1 (q32)
   - the vector DB shrank from 35 MB to 9 MB (-74%): cheaper to embed, faster to search
   Citations were pushing the right chunks DOWN the list, not OUT of it.
7. **Prediction check, Exp 2:** I predicted simple + messy. Neither moved (simple was already at the ceiling).
   cross_doc didn't move either, so even the suggested alternative was wrong.

**Winner: `clean` (recursive, 800 / 150, references removed).** Best MRR among the 800-size setups, no category
got worse, and 74% less data. Day 5 builds on this setup.

### The 8 questions every setup still misses (hybrid)
| id | category | likely cause |
|---|---|---|
| q39, q40 | messy | PDF extraction scrambled the sentence (infobox/captions woven in) |
| q41 | multi_passage | needs two passages far apart in the Tesla article |
| q43, q44, q45 | cross_doc | one query, top 5 from one company |
| q23 | hard (table) | table rows separated from their header; only found with 1200 chunks |
| q33 | simple | several chunks mention Denny's (infobox caption, 2023 plaque); evidence is pinned to one of them |

## Next
- [x] Rebuild and score `clean` with the fixed regex
- [ ] Commit (chunking.py is not committed yet)
- [ ] Day 5: make the eval use `clean` by default, then fix the BM25 tokenizer and revisit the 0.5 threshold
