# Safe Queries Without Template Strings

A Python 3.13 service builds its SQL from small templates. Python 3.14's template strings would
keep the values apart from the SQL text, but they are not available here, so you write a helper
on top of `string.Formatter` that does the same job. The kata's `requires-python` is 3.13, so a
`t"..."` literal fails ruff. Press **Enter** to create the kata folder and open it.
