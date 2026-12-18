# Hexagonal Quotes

A small shipping-quote service works, sort of: the cheapest carrier is not always picked, only
one carrier from `application.properties` is wired, a wrong rate is accepted silently, every
Actuator endpoint is public, and the domain imports Spring. Reshape it into **ports and
adapters** and make it ready for production. `POST /quotes` with
`{"weightGrams": 9000, "zone": "domestic"}` answers `{"carrier": "swift", "priceCents": 1800}`.

## 1. The domain (`dojo.quotes.domain`): plain Java

- `Parcel(weightGrams, zone)` rejects a weight `<= 0` with `IllegalArgumentException`.
- `QuoteService(List<CarrierRates>)` keeps **its own copy** of the list. `cheapest(parcel)`
  asks every carrier, ignores those that return an empty price, and returns the lowest
  `Quote`; on a tie, the carrier whose name comes first alphabetically. When nobody takes the
  parcel it throws `NoCarrierAvailable` (its message is given). `carrierCount()` says how many
  carriers it knows.
- Nothing in this package may name a Spring or Jakarta type, not even an annotation, nor
  anything from `adapters`, `web` or `config`. `CarrierRates` is the **port**.

## 2. The adapters

- `adapters.TableRates(name, baseCents, perKgCents, maxGrams, zones)`: `baseCents +
  perKgCents × every started kilo` (1 001 g is 2 kg), for parcels up to `maxGrams` inclusive,
  and only to its `zones`; empty otherwise.
- `adapters.FlatRates` (named `flat`, `quotes.flat.price-cents` for any parcel) exists only
  when `quotes.flat.enabled=true`.
- `web.QuoteController` validates the body (`weightGrams` positive, `zone` not blank → 400)
  and maps `NoCarrierAvailable` to a **422** `ProblemDetail` whose `detail` is the message.
  The web adapter talks to the domain only: it never names `adapters` or `config` types.

## 3. Wiring and configuration (`dojo.quotes.config`)

- `QuotesProperties` binds `quotes.carriers.<name>.*` and is **validated at startup**:
  `baseCents >= 0`, `perKgCents > 0`, `maxGrams > 0`, `zones` not empty, at least one carrier.
  A wrong value stops the application with an error that names the property.
- `QuotesConfig` builds the `QuoteService` bean from **every** configured carrier plus any
  other `CarrierRates` bean (such as `FlatRates`). Adding a carrier is a change to
  `application.properties` only.

## 4. Production

- Readiness (`/actuator/health/readiness`) includes a health indicator named `carriers`, UP
  with a `count` detail, and shows its components and details.
- Only `health` and `info` are exposed over HTTP.
- On shutdown the server finishes requests in flight for up to **20 s**.

There are 2 tests in `src/test/java/dojo/QuotesTest.java` and 19 hidden ones.
