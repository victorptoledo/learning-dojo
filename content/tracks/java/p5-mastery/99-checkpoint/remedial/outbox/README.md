# Outbox

Practice for the *Final Exam*. A small service formats messages and delivers them on a worker thread. Write
its three parts.

## 1. `Styles.named(name)`: no reflection

A native image cannot find a class by a name built at run time. Keep an **explicit map** from name to
function: `plain` returns the text as it is, and `loud` returns it in upper case with `!` at the end. An
unknown name is an `IllegalArgumentException`.

## 2. `Settings.fromEnv(env)`: every problem at startup

It checks everything and throws **one** `SettingsException` with **all** the problems, in this order:

| Key | Rule | Default | Problem |
| --- | --- | --- | --- |
| `PORT` | whole number, 1 to 65535 | 8080 | `PORT: 'abc' is not a port` |
| `STYLE` | a name that `Styles` knows | `plain` | `STYLE: unknown style 'fancy'` |
| `TOKEN` | required | none | `TOKEN: missing` |

Values are trimmed, and a blank value counts as missing. `Settings.toString()` is written to the startup
log, so it must not show the token: `Settings[port=8080, style=plain, token=***]`.

## 3. `Outbox`

| Member | Does |
| --- | --- |
| `send(text)` | Hands the text to the worker and returns `true`; `false` after `close`, without throwing |
| `close(grace)` | Stops taking texts, waits up to `grace` for the ones it accepted, and only then **interrupts** the worker. Returns how many accepted texts were **lost**: never delivered because of the shutdown |

The one worker thread formats each text and gives it to `delivery`. When `delivery` throws, the text has
**failed**, which is not the same as lost: log it **once**, at `WARNING`, with the **exception attached**, and go
on with the next text. A delivery that throws because `close` interrupted it is lost, and is not logged.

Before each delivery, log the text at `DEBUG` **lazily**: `logger.log(Level.DEBUG, () -> "sending " + text)`,
so that nothing is built when the level is off.

> [!TIP]
> `Executors.newSingleThreadExecutor()`, `shutdown()`, `awaitTermination`, then `shutdownNow()` and
> `awaitTermination` again. Count accepted, delivered and failed texts with `AtomicInteger`, and the rest
> is what was lost.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
