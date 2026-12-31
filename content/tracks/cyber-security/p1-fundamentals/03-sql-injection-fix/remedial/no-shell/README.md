# No Shell, Please

Practice for *Fix the SQL Injection*. The same mistake lives in another place: a text from a user becomes part of a **command**. The starter has a small tool for photos that runs `os.system(f"tar -czf {name}.tar.gz {folder}")`. A folder with the name `cats; rm -rf ~` is the end of the day. Repair `photos.py` without
changing what it does for honest names.

- `archive_command(name, folder)` returns the command as a **list** of arguments for `subprocess.run`, so that no shell reads it: `["tar", "-czf", "cats.tar.gz", "--", "cats"]`.
- The `--` ends the options. Without it, a folder with the name `--checkpoint-action=exec=…` is an option for `tar`, and it runs a program, also without any shell.
- `archive(name, folder, base, run=subprocess.run)` checks both texts, then calls `run(command, cwd=base, check=True)` and returns the path `base / "cats.tar.gz"`.

The checks raise `ValueError` before anything runs:

- `name`: 1 to 40 letters `a-z A-Z`, digits, `-` and `_`, and it does not begin with `-`. The **whole** text must fit, also a line break at the end is wrong;
- `folder`: a folder that is really there and that is **inside** of `base` after all `..` and links are resolved. `base` itself is not allowed. Spaces, quotes and `;` in the name of a real folder are fine: without a shell they are only letters. The command gets the text of the user, not the resolved path.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
