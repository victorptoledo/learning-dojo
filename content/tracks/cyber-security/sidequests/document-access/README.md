# Sidequest: Document access

Broken access control has been number one of the OWASP Top 10 for years, and it is rarely a
missing login: it is a check that forgot the organisation, a share link that never expires, an
error message that confirms the document exists. You write the access rules of a small
document app in `access.py`, in three stages:

1. **Permissions:** one function that decides, by organisation, owner, share role and admin,
   and always says why.
2. **Share links:** random tokens shown once, stored only as hashes, limited in role and time.
3. **A guard:** decisions turned into exceptions that do not leak what exists, an audit of
   every denial, and lists filtered to what the user may read.

How it is checked:

- The starter declares `User`, `Document` and `Decision`; the tests build them and check every
  decision and its reason, so the reasons are part of the contract.
- Use the standard library only (`secrets`, `hashlib`, `hmac`). `tests/` is yours too.

When you are done, `[A]` copies a review prompt: ask an AI which IDOR your rules would still
let through once they sit behind an HTTP API.
