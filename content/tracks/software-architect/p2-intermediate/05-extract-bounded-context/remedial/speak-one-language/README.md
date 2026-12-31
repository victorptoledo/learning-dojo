# Speak One Language

Practice for *Extract a Bounded Context*. Inside of one context, each thing has **one** word, and people, texts and code all use it. The next context may use the same word for something else. Write a glossary that the build can check: `Glossary(List<Term> terms)`. A `Term` says: in this `context`, the `word` is right, and the
`insteadOf` words are wrong.

```java
new Term("sales", "customer", Set.of("client", "user"))
new Term("support", "client", Set.of("customer"))
```

**`static List<String> words(String name)`** cuts the name of a class, method or field into words in lower case: `ClientId` → `client, id`; `newHTTPClient2` → `new, http, client, 2`; `MAX_USERS` → `max, users`. A run of capital letters is one word, but its last letter belongs to the next word when a small letter follows.

**`List<String> check(String context, List<String> names)`** returns a line for each wrong word, in the order of the names and of the words in them:

```text
ClientId: in sales, say customer, not client
```

Also the simple plural is wrong: a wrong word with an `s` at its end. The text then has the plural of both: `say customers, not clients`. Words of several parts do not exist here.

**`Map<String, Set<String>> sameWord()`** returns the words that are right in more than one context, with these contexts, all sorted. These are the places where two teams talk about different things and do not notice. At the border between them, somebody must translate.

A context that contradicts itself throws an `IllegalArgumentException` in the constructor: the same word is right and wrong, or one wrong word has two right ones.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
