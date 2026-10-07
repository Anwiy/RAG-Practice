# Day 1 Logged Failures.
Out of the 20 Question from day01_questions.md, 12 passed with solid results (Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q12, Q16, Q17, Q18, Q20).

2 Passed partially. for Q11, the RAG system missed the 2009 co-founder settlement. and for Q19 it refused rather than asking "which company?"

5 Failed. Q9, Q10, Q13, Q14, Q15.

and for the Chained Questions. as expected, it broke on the follow ups. but for Chain B, question 2 passed by luck, the BM25 happened to match the Hawthorne chunk. dont count that as working.

## Detailed Explanations For the Failed Questions
1. Q9: it generated a wrong Series A amount. its a data/chunking failures because a Blank line cut the sentence in half, and the model trusted the half it got.
2. Q13: Texas HQs. the problem is in the retrieval. The vector search returned 0 chunks, because nothing cleared the 0.5 threshold, therefore the BM25 returned junk.
3. Q14 and Q15: comparisons across companies. the problem is also in retrieval. Q14's vector top 5 were all Nvidia, with no microsoft chunks. Q15's context was mostly citations.
4. Q10, SpaceX's first orbit: retrieval. The answer is in the intro, but that sentence is woven together with infobox text ("Company type Private", "Industry Space"), so it never ranked.

## Follow Up Findings
Follow-ups: no conversation memory, a known gap.

1. BM25 found the right passage in only 5 of 26 runs. Its results jump between companies at random. This confirms the tokenizer bug: "Nvidia?" doesn't match "Nvidia", and case differences break matches too.
2. The vector search returned nothing in 7 of 26 runs because of the 0.5 threshold. In those runs, "hybrid" is just bad BM25.