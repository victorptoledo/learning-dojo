# Sealed Letter

Practice for *Secrets Hygiene*. The image ships `letter.txt` with a seal, a checksum made with a secret key. The starter
copies `seal.key`, makes the seal with `seal.sh` and then removes the key with `rm`:

```text
docker run --rm letter      ->  the letter and its seal
```

The file is gone in the last layer, and still there in an earlier one: everybody who has the image can take it out. The
note in `ENV` is no better.

| Rule | How it is checked |
| --- | --- |
| `/letter/letter.txt` and `/letter/letter.seal` are in the image, and the output is the same as before | the files, the output |
| the key is used only in an **earlier stage** named `seal`; the last stage copies the two results from it | the Dockerfile |
| no step of the final image mentions the key | `docker history` |
| the variable `SEAL_HINT` is gone | `Config.Env` |
| the image has no `seal.key` and no `/work` | the files |
| `.dockerignore` keeps `.env` out of the build | the file |

Try it on the starter: `docker build -t letter .`, `docker history --no-trunc letter`, and
`docker save letter | tar -t` to see its layers.

> [!NOTE]
> A stage hides the key from whoever pulls the image, not from whoever has the builder's cache. In real life give it to one
> `RUN` with `--mount=type=secret`. The dojo builds without secrets, so here a stage has to do.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
