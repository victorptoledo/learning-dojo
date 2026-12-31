# Merge Patch

Practice for *Idempotency Keys*. A payment needs a key because "add 10 euros" twice is not the same as once. Other changes are safe by themselves: "set the city to Porto" twice is still Porto. **JSON Merge Patch** (RFC 7396) is made of such changes. Write `MergePatch` for JSON as Java objects: `Map<String, Object>`, `List`, `String`,
numbers, `Boolean` and `null`.

**`Object apply(Object target, Object patch)`**:

- the patch is not an object (a map): the result **is** the patch, lists too. A list is always replaced as a whole;
- the patch is an object: go through its members. `null` **removes** this member from the target. Everything else is applied to the member of the target in the same way, also deep inside;
- a target that is not an object counts as an empty one;
- neither the target nor the patch changes. Maps in the result keep the order of the target, and new members come at the end.

**`Object diff(Object from, Object to)`** makes the smallest such patch, so that `apply(from, diff(from, to))` equals `to`: members that are equal are not in it, a member that is gone is `null`, and two objects are compared inside. Without a difference between two objects, it is an empty map.

**`boolean canDiff(Object to)`**: a merge patch cannot set a member to `null`, because `null` means "remove". So the result is `false` when an object in `to` has a member that is `null`, also deep inside. Lists are different: a list is replaced as a whole, so everything in it arrives as it is. Do not look into lists.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
