# Less Is More

Practice for the *Final Exam*. Somebody learned all patterns last month. `LegacyWelcome` greets the visitors of a page with a singleton, an abstract factory, three strategies, a visitor and a builder. Nobody ever added a fourth greeting. Every pattern has a price, and here nobody gets anything for it.

Write **`Welcome.text(String name, int hour)`** with the same results, as simply as you can:

- one class with `static` methods, without fields that change, without interfaces and without other types;
- at most **25 lines** in the file, without empty lines and comments.

Read the old code carefully. Two of its rules hide in the middle of the patterns, and they must survive: what happens to a name that is empty, and what happens to an hour that does not exist.

Then answer one question for yourself, before you look at the tests: which **real** change would make a strategy worth its price here? "Maybe one day we need it" is not a change.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
