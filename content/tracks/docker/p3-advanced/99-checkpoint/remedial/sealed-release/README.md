# Sealed Release

Practice for *Checkpoint 3*. `door.sh` opens a door for who knows the password. It reads the password from the file named in
`PASSWORD_FILE`, and prints `door: no password` when there is none. Fix the two files of the starter.

**Dockerfile**

| Finding | What the fixed image must do |
| --- | --- |
| the tag `alpine:3.24` can move to other content | pin it: `alpine:3.24@sha256:...` |
| the password is in the image | no `PASSWORD` variable and no `password.txt`; `PASSWORD_FILE=/run/secrets/door_password` instead |
| nobody knows what it is | `ARG VERSION=1.2.0` feeds the label `org.opencontainers.image.version`, and `org.opencontainers.image.source` is an `https://` address |
| it runs as root | the numeric user `10001:10001` |

Get the digest with `docker buildx imagetools inspect alpine:3.24`, or read it from `docker pull alpine:3.24`.

**compose.yaml** (checked with `docker compose config`, not started)

| Finding | What the fixed file must say |
| --- | --- |
| the image has the tag `latest` | `ghcr.io/dojo-example/door:1.2.0` |
| the password is a variable | the secret `door_password`, from `./secrets/password.txt`; the password itself stands nowhere in the file |
| it can write and has every capability | `read_only: true` and `cap_drop: [ALL]` |

A service with `secrets: [door_password]` finds it in `/run/secrets/door_password`. The container itself must start without a
password too: the dojo runs it that way.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
