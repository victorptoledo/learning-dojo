# Sidequest: Fix a vulnerable web app

`app.py` is **Notes**, a small FastAPI app: people log in, write notes, search them, download
shared files, preview links, and read their notes through an API with a token. For honest
users everything works. For everyone else it is open in a dozen places. Close them, stage by
stage, without breaking what honest users do.

`store.py` (SQLite in memory, scrypt password hashes) is given and correct. `create_app` takes
its outside world as arguments: the store, the files folder, the token secret, a DNS
`resolve(host)`, a `fetch(url, ip)` and a clock, so the tests run without a network and attack
the app through FastAPI's `TestClient` at `https://notes.example`.

- `pytest` runs your tests and the dojo's; `ruff check` and `ruff format --check` are checked
  too. Every dojo test is an attack, or an honest request that must keep working.
- The standard library is enough for every fix: `secrets`, `hmac`, `html`, `re`,
  `ipaddress`, `pathlib`, `urllib.parse`.

Only attack software you own or are allowed to test. This app is yours.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
