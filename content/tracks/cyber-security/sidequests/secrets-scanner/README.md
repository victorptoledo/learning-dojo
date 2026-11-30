# Sidequest: Secrets scanner

An AWS key pushed to a public repository is found by bots in minutes. You build the two
tools that stop that on a developer's machine, from an empty folder:

1. **The scanner, in Python** (`secretscan.py`, checked on `dojo-python`), in three stages:
   the rules for cloud keys, tokens, private keys and passwords, with the secret never printed;
   fewer false alarms with entropy, placeholders, an inline allow and an ignore file; then
   reading staged content from standard input and printing JSON for CI.
2. **The hook, in bash and Git** (`pre-commit.sh`, checked on `dojo-linux`): a `pre-commit`
   hook that scans what is staged, blocks the commit when it finds a secret and fails closed
   when the scanner breaks.

How it is checked:

- Each stage runs the tests of every stage up to it, each on its own image: on stage 4 the
  Python tests keep running on `dojo-python` while the hook runs real commits on `dojo-linux`.
- The two halves meet at a command line: the hook calls `secretscan scan --stdin-name PATH`,
  exactly what stage 3 defines. `dojo-linux` has no Python, so the hook's tests use a stand-in
  scanner that speaks the same command line.
- The command lines, output formats and exit codes are the contract. How you structure the
  code is yours. Use the Python standard library only.
- The tests build their fake keys at run time, so no real-looking key ever sits in a file.
  Do the same in your own tests, or mark the line with `secretscan: allow`.

When you are done, `[A]` copies a review prompt: ask an AI which secrets your rules still
miss and which harmless strings they still flag.
