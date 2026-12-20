# Deprecations Without warnings.deprecated

A library on Python 3.12 is renaming part of its API and must warn the people who still call the
old names. `warnings.deprecated` (PEP 702) only arrived in 3.13, so you write the decorator. The
kata's `requires-python` is 3.12, so you can use type parameter lists, and ruff fails on newer
syntax. Press **Enter** to create the kata folder and open it.
