# Day 1: Test questions

Run each question in `3_hybrid_search.py`. Compare the answer with **Expected**.
Each source points to the line in `docs/` that contains the answer, so you can check
whether that passage shows up in `logs/runs.jsonl`.

---

## A. Easy baseline (these should pass; if they fail, something basic is wrong)

**Q1. How much did Microsoft pay to acquire GitHub?**
- Expected: $7.5 billion. Announced June 4, 2018, closed October 26, 2018.
- Source: Microsoft.txt, lines 480–481
- Tests: the tutorial's own question. Your baseline sanity check.

**Q2. When was Google founded, and by whom?**
- Expected: September 4, 1998, by Larry Page and Sergey Brin.
- Source: Google.txt, lines 14–15
- Tests: simple fact near the top of a document.

**Q3. Where did Nvidia's founders meet to start the company?**
- Expected: a Denny's roadside diner on Berryessa Road in East San Jose (late 1992).
- Source: Nvidia.txt, lines 91–94
- Tests: simple fact, plain wording.

**Q4. Who incorporated Tesla, and when?**
- Expected: Martin Eberhard and Marc Tarpenning, July 1, 2003 (as Tesla Motors, Inc.).
- Source: Tesla.txt, lines 8–9 and 60
- Tests: simple fact.

## B. Keyword traps (BM25 should matter here)

**Q5. Who founded Nvidia?**
- Expected: Jensen Huang, Chris Malachowsky, and Curtis Priem.
- Source: Nvidia.txt, lines 4–6 and 76–90
- Tests: BM25 sees the token `Nvidia?`, not `Nvidia`. Does BM25 still find it?

**Q6. What was BackRub?**
- Expected: the original name of Google's search engine; it checked backlinks to estimate a site's importance.
- Source: Google.txt, line 137
- Tests: a rare word that BM25 should be great at, but the `?` is attached again.

**Q7. Who made Google's first investment, and how much was it?**
- Expected: Andy Bechtolsheim (co-founder of Sun Microsystems), $100,000, August 1998.
- Source: Google.txt, line 161
- Tests: names and numbers inside a long paragraph.

## C. Messy text (sentence mixed with sidebar/infobox text from the PDF)

**Q8. When did Sundar Pichai become CEO of Google?**
- Expected: October 24, 2015 (CEO of Google). He also became CEO of Alphabet on December 3, 2019.
- Source: Google.txt, lines 25–31 (the sentence is broken up by "Nasdaq: GOOG", "Industry", "Internet")
- Tests: can retrieval and the model handle a sentence with junk mixed in?

**Q9. How much did Tesla raise in its Series A, and how much came from Elon Musk?**
- Expected: US$7.5 million in February 2004, including $6.5 million from Musk.
- Source: Tesla.txt, lines 74–77 (mixed with infobox text: "Indian Subcontinent", "Key people")
- Tests: two numbers in a messy passage. Watch for the model mixing them up.

**Q10. When did SpaceX first reach orbit, and after how many failures?**
- Expected: 2008 (September 2008), with Falcon 1, after three failed launch attempts.
- Source: SpaceX.txt, lines 22–23 and 118–119
- Tests: answer spread over an intro sentence and an image caption.

## D. Needs two passages

**Q11. Did Elon Musk found Tesla?**
- Expected: Not originally. Eberhard and Tarpenning incorporated it in July 2003; Musk led the
  February 2004 funding round and became chairman. A 2009 lawsuit settlement allows five people,
  including Musk, to call themselves co-founders.
- Source: Tesla.txt, lines 8–11 and 84–86
- Tests: needs both passages. The model may also answer from its own knowledge instead of the docs.

**Q12. What happened to Nvidia's deal to buy Arm?**
- Expected: announced September 13, 2020, for $40 billion; abandoned in February 2022 because of
  "significant regulatory challenges".
- Source: Nvidia.txt, lines 350–351 and 375–377
- Tests: start and end of a story in different paragraphs.

## E. Across documents (top-5 chunks must cover more than one file)

**Q13. Which companies in these documents are headquartered in Texas?**
- Expected: SpaceX (Starbase, Texas) and Tesla (Austin, Texas).
- Source: SpaceX.txt, lines 4–5; Tesla.txt, lines 4 and 58
- Tests: retrieval has to pull from two files at once.

**Q14. Which was founded first, Microsoft or Nvidia?**
- Expected: Microsoft (April 4, 1975) vs Nvidia (April 5, 1993), so Microsoft.
- Source: Microsoft.txt, line 144; Nvidia.txt, line 76
- Tests: two lookups plus a comparison.

**Q15. Which was the bigger acquisition: Google buying Motorola Mobility, or Microsoft buying LinkedIn?**
- Expected: LinkedIn, $26.2 billion (2016), vs Motorola Mobility, $12.5 billion (2012).
- Source: Microsoft.txt, line 43; Google.txt, line 259
- Tests: two numbers from two files.

## F. Out of scope (the correct answer is "I don't have enough information")

**Q16. Who founded Netflix?**
- Expected: refuse. Netflix appears nowhere in the docs.
- Tests: does it make something up?

**Q17. When was Apple founded?**
- Expected: refuse. Apple is mentioned ~90 times, but never its founding date.
- Tests: the dangerous kind. Retrieval returns Apple-related chunks, and the model "knows" the
  answer (1976) from training. If it says 1976, that's a generation failure (not using only the docs).

**Q18. What is Tesla's stock price today?**
- Expected: refuse. The docs have no live data.
- Tests: does it invent a number?

## G. Vague and reworded

**Q19. Who is the CEO?**
- Expected: ideally asks which company, or lists CEOs per company. A single random CEO is a failure.
- Tests: no company named.

**Q20. How did Google's founders decide which web pages were most important?**
- Expected: PageRank. It judged a site's relevance by the number and importance of pages linking back to it.
- Source: Google.txt, lines 121–127
- Tests: the word "PageRank" isn't in the question. Embedding search should win here, not BM25.

---

## Follow-up chains (ask in order, in one session)

Your hybrid RAG has no memory, so the follow-ups are expected to fail. Log each chain as one failure:
"no conversation memory", fixed in Week 2, Day 2.

**Chain A**
1. When did Google acquire YouTube?  → October 9, 2006
2. How much did they pay?  → $1.65 billion
3. Was it paid in cash?  → No, in Google stock
- Source: Google.txt, lines 246–247

**Chain B**
1. Where is SpaceX headquartered?  → Starbase, Texas
2. Where was it before that?  → Hawthorne, California
3. Why did it move?  → Musk cited California bill AB1955 (posted on X, July 16, 2024)
- Source: SpaceX.txt, lines 4–5 and 304–306
