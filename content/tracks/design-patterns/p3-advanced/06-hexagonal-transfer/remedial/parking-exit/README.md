# The Parking Exit

Practice for *Hexagonal Transfer*. A car park gets a new exit. The rules are new, but the prices still come from an old system that answers with texts such as `RATE|0250|EUR|MAX0018`. Keep that text out of the rules.

- **The port `Prices`** (done): `Rate rateOf(String zone)`. A `Rate` has `centsPerHour` and `centsPerDay`, the most that one day costs. It speaks the language of the car park.
- **The adapter `OldPrices(OldPriceSystem system)`**, an *anti-corruption layer*: it asks `system.query("ZONE=" + zone)` and translates.

| The old system says | It means |
| --- | --- |
| `RATE\|0250\|EUR\|MAX0018` | 250 cents per hour, at most **18 euros** per day (the second number is in euros) |
| `RATE\|0250\|EUR\|MAX0000` | no limit for a day: use 24 hours |
| `ERR\|404` | an unknown zone: `UnknownZoneException` with the zone as the message |
| anything else | `IllegalStateException` that contains the text |

- **The use case `ParkingExit(Prices prices)`**: `long fee(String zone, Instant in, Instant out)`. The first 15 minutes are free (up to 15:00 exactly). After that every **started** hour costs one hour, counted from `in`. Every full 24 hours cost `centsPerDay`, and the hours of the last day cost at most `centsPerDay`.
  When `out` is before `in`: `IllegalArgumentException`.

`ParkingExit` must not know the old system: no `split`, no `|`, no `OldPrices`. The tests give it a lambda.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
