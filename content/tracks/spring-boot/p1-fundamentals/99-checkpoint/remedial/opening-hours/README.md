# Opening Hours

Practice for *Checkpoint 1*. A shop wants to show on its site if it is open. The hours are in `application.properties`:

```properties
shop.opens=09:00
shop.closes=18:00
shop.closed-on=SUNDAY,MONDAY
```

1. **`ShopProperties`**: turn the record into `@ConfigurationProperties("shop")` with a `LocalTime opens`, a `LocalTime closes` and a `Set<DayOfWeek> closedOn`. Spring
   converts the texts. In the compact constructor: a missing `closedOn` becomes an empty set, and `closes` must be after `opens`, otherwise throw an
   `IllegalArgumentException`. The application then does not start with wrong hours.
2. **`ShopConfig`**: enable the properties, and make a bean `Clock` with `Clock.systemDefaultZone()`.
3. **`OpenController`**: `GET /open` answers `{"open": true, "message": "Open until 18:00"}` or `{"open": false, "message": "Closed"}`. The shop is open **from** `opens` and
   closed **at** `closes`.

Get the time only from the injected clock: `LocalDateTime.now(clock)`. The tests put a clock that stands still in the constructor. With `LocalDateTime.now()` a test
would pass in the morning and fail at night.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
