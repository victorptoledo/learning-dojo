# Two Classes in One

Practice for *Break the Cycle*. That kata was about coupling **between** packages. The other side is **cohesion**: do the things inside belong together? Look at this class:

```text
fields:  names, mails, taxRate
addUser   uses names, mails       invoice  uses taxRate, calls round
sendMail  uses mails              round    uses nothing
```

`addUser` and `sendMail` share a field. `invoice` calls `round`. But no line leads from the first pair to the second one. These are two classes with one name. Write `Cohesion`. A `Method` has a `name`, the `fields` that it uses and the methods of the same class that it `calls`.

- **`List<Set<String>> groups(List<Method> methods)`**: two methods belong together when they use a common field, or when one calls the other. "Together" goes on: if A belongs to B and B to C, all three are one group. Each group is a sorted set, and the groups are sorted by their first name.
- **`Optional<String> advice(List<Method> methods)`**: a text when there is more than one group, and empty otherwise:

  ```text
  split into 2: [addUser, sendMail] with mails, names; [invoice, round] with taxRate
  ```

  After `with` come the fields of the group, sorted, or `no fields`.

Two things do not count, or every class would look fine:

- **constructors** (the method name is `<init>`) touch all fields: leave them out, also as the target of a call;
- **plain getters and setters**: a method that begins with `get`, `is` or `set`, uses exactly one field, calls nothing and is **not called** by any other method. Leave it out.

A call to a method that is not in the list, for example an inherited one, connects nothing.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
