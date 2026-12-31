# Dice Words

Practice for *Password Policy*. A person makes `Summer2030!` and feels safe. A machine that throws dice makes `lamp river cactus`. How strong is it really? Write `passphrase.py`.

| Function | Returns |
| --- | --- |
| `make(words, count, pick=secrets.choice)` | `count` words from the list, joined with a space. `pick` chooses one item of a list; the default uses the safe random numbers of the system |
| `bits(words, count)` | the strength in bits: `count * log2(number of different words)` |
| `words_for(words, wanted_bits)` | the smallest `count` that has at least so many bits |
| `years(strength, guesses_per_second)` | the years (365 days) until somebody has tried **half** of all possibilities: this is the average time to be found |

- A list with the same word twice looks stronger than it is. `make` must choose from the **different** words, in the order in which they come first.
- Fewer than 2 different words, or a `count` below 1: `ValueError`, for all three functions with `words`.

Then think about it: the attacker may know your list and that you used it. The strength is only in the dice. This is why `random.choice` is not allowed here: its numbers can be predicted.

For a list of 7,776 words: four words have 51 bits, six words have 77. With 10 billion guesses per second, four words last 2 days, and six words last more than 100,000 years.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
