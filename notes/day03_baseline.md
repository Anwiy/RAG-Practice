1. Your retrieval hit@5 is 0.90, but users say the answers are often wrong. Where is the problem most likely to be?
= it'll probably be in the generation stage. the system retrieved the right chucks but the model might fail to synthesize the context, leading to wrong generated answers. 
2. Your hit@5 is 0.40. Would switching from GPT-4o to a smarter model fix that? Why or why not?
= no it wouldnt. because the failing stage is the chunking and embedding stage.
3. Why can you run a retrieval eval 50 times a day, but not an answer-quality eval?
= because answer-quality evals needs an expensive or massive LLM model to judge or Human-interference to judge the quality of the answer.


## Hybrid retrieval check on 5 logged questions (from logs/runs.jsonl)

| # | Question | Evidence | Hybrid rank |
|---|---|---|---|
| 1 | How much did Microsoft pay to acquire GitHub? | "acquisition of GitHub for $7.5 billion" | 5 |
| 2 | When was Google founded, and by whom? | "Google was founded on September 4, 1998" | 1 |
| 3 | Tesla Series A amount | "the company raised US$7.5 million" + "including $6.5 million" | miss (only "$6.5 million" found, at rank 3; first phrase absent) |
| 4 | Which companies are headquartered in Texas? | "headquartered at the Starbase development site" + "Headquarters Austin, Texas" | miss (neither phrase in top 5) |
| 5 | How did Google's founders decide which pages were most important? | "They called this algorithm PageRank" | 2 |

- Hit@5 = 3/5 = **0.60**
- MRR = (1/5 + 1/1 + 0 + 0 + 1/2) / 5 = 1.7 / 5 = **0.34**


## Predictions (before running)
- Vector hit@5: 0.30  because on Day 1 Vector only found 7 out of 26 (around 27%), because of the 0.5 threshold. in the new run with the new question, maybe it'll increase slightly but maybe needs to up the threshold a little bit. 
- BM25 hit@5:   0.25  because on Day 1 BM25 found the right passage in only 5 of 26 runs (about 20%), and its tokenizer keeps punctuation attached ("Yammer?" won’t match "Yammer"). Many of my new questions contain rare exact names like Kinect, Wiz and Dragonfly, which keyword search should be good at, so I’m guessing slightly above 20%.
- Hybrid hit@5: 0.25  because in the first Day run, its just as bad as BM25 because the Vector Search failures causes the BM25 to return bad answers causing bad scores in the Hybrid.

## Results (After Running)
Category	n	Vector	BM25	Hybrid
simple	23	0.91	0.70	0.96
hard	5	0.80	0.80	0.80
messy	3	0.33	0.33	0.33
multi_passage	2	0.50	0.00	0.00
cross_doc	3	0.00	0.00	0.00

