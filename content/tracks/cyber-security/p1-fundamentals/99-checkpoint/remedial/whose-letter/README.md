# Whose Letter Is It?

Practice for *Checkpoint 1*. The most common hole on the web has no clever attack at all: change `/letters/41` to `/letters/42` in the address and read somebody else's letter. The starter has a `MailRoom` that checks only if you are logged in. Close the holes in `mailroom.py`.

A `User` has a `name` and a `role`: `resident` or `clerk`. A `Letter` has `id`, `owner`, `text` and `opened`.

| Method | Who may do it |
| --- | --- |
| `read(user, letter_id)` | only the owner gets the text, and the letter is `opened` then. A clerk sorts letters, but does not read them |
| `list(user)` | a resident gets the ids of the own letters, a clerk those of all letters; sorted |
| `deliver(user, owner, text)` | only a clerk. It returns the id of the new letter |
| `forward(user, letter_id, new_owner)` | the owner **or** a clerk, only while the letter is not opened |
| `throw_away(user, letter_id)` | only the owner |

- Without a user (`None`): `NotLoggedIn`, for every method and before everything else.
- A letter that does not exist and a letter that this user must not know about give the **same** `NotFound` with the same message `no such letter`. Otherwise a stranger can count your letters.
- A user who may know about the letter but may not do this gets `Forbidden`. So a clerk who wants to read gets `Forbidden`, and a resident who wants to deliver, too. Forwarding an opened letter: `Forbidden`, for the owner and for the clerk.
- An unknown role has **no** rights: it is not a clerk, and it owns nothing here, even if the name fits.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
