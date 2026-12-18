# Sidequest: Document digest

A 200-page contract does not fit in one prompt, and even when it does, models miss what sits in
the middle. The reliable pattern is **map-reduce**: ask the pieces that matter for what they
know, check what comes back, then answer from the checked pieces with citations. You build that
pipeline in `digest.py`, offline: the model replies are given to your functions as strings.
Four stages:

1. **Chunks:** paragraphs grouped under a token budget, overlapping so nothing is cut out of
   its context.
2. **Retrieve:** BM25 picks the chunks worth asking, in an order that keeps the weakest out
   of the edges, then a prompt per chunk asks for facts and a parser survives chatty replies.
3. **Synthesis:** facts merged across chunks, a prompt that numbers them, and a check that every
   sentence of the answer cites real facts.
4. **Judge:** an LLM judge with a rubric, pairwise comparison asked in both orders, and how
   much the judge agrees with people.

How it is checked: pytest imports `digest` and calls what each stage README names; `ruff`
checks the style. Run `uv run pytest` locally. Copy each prompt constant exactly as its stage README
writes it: the tests compare prompts character by character.

When you are done, `[A]` copies a review prompt: ask an AI which questions map-reduce answers
badly (ones that need facts from two distant chunks at once) and what to change for them.
