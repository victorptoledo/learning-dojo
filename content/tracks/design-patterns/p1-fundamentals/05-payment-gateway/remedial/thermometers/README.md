# Thermometers

Practice for *Payment Gateway*. Your program knows one interface: `Thermometer`, with `double celsius()`. Bring the rest of the world behind it. `FahrenheitProbe` is the class of a factory: you cannot change it.

1. **`ProbeAdapter(FahrenheitProbe probe)`** is an **adapter**. The probe gives **tenths** of a degree Fahrenheit as an `int`: `2120` is 212 °F, and that is 100 °C. When it is broken it does not throw, it returns `-9999`: throw an `IllegalStateException("probe is broken")` instead. The
   formula is `(f - 32) * 5 / 9`.
2. **`Cached(Thermometer inner, Duration age, Clock clock)`** is a **decorator**: it is a `Thermometer` and has one. It asks the inner one, remembers the answer and gives it again until it is **as old as** `age`. An exception goes through and is not remembered.
3. **`Averaged(Thermometer inner, int readings)`** is another decorator: every call asks the inner one that many times and gives the mean.

The order of the layers matters. `new Cached(new Averaged(probe, 3), …)` asks the probe three times per minute. `new Averaged(new Cached(probe, …), 3)` gives the mean of three times the same number.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
