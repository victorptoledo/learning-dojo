# A Fair Order

Practice for *Example Picker*. You have good examples. Now, in which **order** do they stand in the prompt? It matters more than you think: a model repeats the label that it saw last, and the one that it saw most. Write `order.py`. An `Example` has an `input` and an `output`, the label.

**`problems(examples) -> list[str]`** reads the finished list and returns, in this order:

1. for each input that is there with **different** labels: `'free money' is both ham and spam`. Compare the inputs without case and with any spaces as one, show the first way in which it was written, and sort the labels. In the order of the first appearance;
2. `spam has 5 of 6 examples` for a label with more than **half** of the examples, when there are at least two different labels and at least four examples;
3. `the last 3 examples are spam` when the end of the list has the same label three times or more (all of them, not only 3), and another label is there too.

**`fair_order(examples) -> list[Example]`** returns the same examples in a better order:

- Take turns: at each step, use the label with the most examples left. With the same number, the one that was **not** used for the longest time, never used ones first, and then the one that appears first in the list.
- But never the label of the step before, when there is any other label left.
- Examples with the same label keep their order.

With 5 × `spam` and 1 × `ham`, four of the `spam` stay in a row. No order can repair that: you need other examples, and rule 2 tells you.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
