# Deny Wins

Practice for *Access Check*. That kata used roles and relations. Many clouds use a third way: a list of **policies** in which each rule allows or denies. Write `Policies(List<Rule> rules)` with `Decision check(Request request)`.

A `Request` has a `user`, an `action` such as `photos:delete`, a `resource` such as `album/7/photo/3`, and `facts`, a map such as `{mfa=true}`. A `Rule` has:

- `name`, and `effect`: `ALLOW` or `DENY`;
- `users`, `actions` and `resources`: lists of **patterns**. The rule fits when one pattern of **each** list fits. In a pattern `*` stands for any number of characters, also none and also `/`. All other characters are what they are: a `.` is only a dot;
- `facts`: all of them must be the same in the request. A fact that the request does not have does not fit.

The decision, in this order:

1. A `DENY` rule fits: no. It does not matter how many rules allow it, or in which order they are.
2. An `ALLOW` rule fits: yes.
3. Nothing fits: **no**. What nobody has allowed is forbidden.

`Decision(allowed, reason)`: the reason is the name of the **first** rule in the list that decided, or `no rule` for the third case. It goes to the log, so that a person can find out why. In the pattern of a resource, `{user}` stands for the name of the user who asks: `home/{user}/*`. The name must not work as a pattern: a user with
the name `*` gets only the folder `home/*/`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
