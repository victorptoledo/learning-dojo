# Config Layers

Practice for *Resilient Client*. A Spring Cloud **Config Server** keeps the settings of all services in one place. For the service `billing` with the profile `prod` it combines four files. Write that rule by hand, in plain
Java: **`ConfigServer(Map<String, Map<String, String>> files)`**. The key of a file is its name without the extension.

**`settings(application, profile)`** returns the final settings. A later file replaces the values of an earlier one:

1. `application`: for every service
2. `billing`: this service
3. `application-prod`: every service in this profile
4. `billing-prod`: this service in this profile

A file that does not exist is skipped. The profile can be `null`: then only the first two count.

**Placeholders.** After the files are combined, a value can use another setting:

| Text | Becomes |
| --- | --- |
| `${db.host}` | the final value of `db.host`, whose own placeholders are filled in too |
| `${db.port:5432}` | the same, or `5432` when there is no such setting |

A placeholder without a value and without a default throws an `IllegalArgumentException` with the missing key in its message. Two settings that use each other in a circle throw an `IllegalStateException`. There are no placeholders inside a
default, and a value can have several.

Combining comes first, and that is the point: `application` can say `db.url=jdbc:${db.host}/app` once, and each profile only changes `db.host`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
