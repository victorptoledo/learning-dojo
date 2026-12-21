# Frozen Settings Without frozendict

A Python 3.14 application reads its settings from several layers (defaults, a file, the
environment) and passes the result around. It must not change after loading, and it must be
hashable so functions that take it can be cached. Python 3.15's `frozendict` would do this; on
3.14 you write it. The kata's `requires-python` is 3.14, so unpacking in comprehensions fails
ruff. Press **Enter** to create the kata folder and open it.
