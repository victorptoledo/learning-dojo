# Sidequest: Login sessions

The JWT kata signs and checks one token. A real login needs more: a short access token the
API checks on every request, a long refresh token that gets a new one, a way to notice when a
refresh token was stolen, and a page where the user ends the sessions they do not recognise.
You write that session layer in `Auth.java`, in three stages:

1. **Login:** a token pair for the right password, the same answer for every wrong one, and a
   lockout that stops guessing before it reaches the slow password check.
2. **Refresh:** refresh tokens that rotate, expire, end with the session, and revoke the whole
   session when one is used twice.
3. **Your devices:** the active sessions of a user, logout, logout everywhere, ending another
   session, and at most five sessions per user.

How it is checked:

- The starter declares the contract types (`TokenPair`, `Principal`, `AuthException`, `Users`)
  and `Auth`'s constructor, which takes the user directory and a `Clock`: the tests move the
  clock by hand and count the calls that reach `Users.check`.
- Refusals are an `AuthException` whose `reason()` is the exact text the stage names.
- Everything is kept in memory; plain Java 25, no libraries. `src/test` is yours.

When you are done, `[A]` copies a review prompt: ask an AI where these tokens should live in a
browser (cookie flags, storage) and what changes when two API servers share the sessions.
