# The Thought Tree

The reasoning lesson described tree of thoughts: propose a few next steps, have the model
judge each partial solution, keep the best and prune the rest. Here you write that loop:
parsers for the model's proposals and verdicts, and a breadth-first beam search that counts
its calls, prunes below a threshold and stops at a goal. Press **Enter** to create the kata
folder and open it.
