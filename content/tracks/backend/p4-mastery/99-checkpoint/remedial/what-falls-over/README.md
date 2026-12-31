# What Falls Over?

Practice for the *Final Exam*. On the picture in the wiki, thirty services are connected with arrows. Nobody can say what happens when `currency` stops. Write `ServiceMap(List<Dependency> dependencies)`.

A `Dependency(from, to, hard)` says that `from` calls `to`. When it is **hard**, `from` cannot work without `to`. When it is soft, `from` still works, but worse: no recommendations, an old price.

- **`Effect fails(String service)`** returns an `Effect(down, worse)`, two sorted sets. `down` are all services that stop: the service itself, everything that needs it hard, everything that needs *those* hard, and so on. `worse` are services that are not down, but have a soft dependency on something that is down. That does not go further: a
  service that is only worse still answers.
- **`List<String> mostDangerous(int count)`** returns the services with the largest `down`, the largest first, the same size by name. This is where the money for a second copy goes.
- **`double availability(String service, Map<String, Double> own)`** calculates what a service can promise at best: its own part times the own part of **every** service that it needs hard, directly or through others. Each one counts **once**, also when two ways lead to it. Three services with 0.999 in a row are 0.997.
- **`Optional<List<String>> startOrder()`** returns an order in which everything can start: a service after all that it needs hard. When several are possible, the first name in the alphabet goes first. With a circle of hard dependencies, nothing can ever start from zero: empty.

An unknown service throws `IllegalArgumentException`. Circles are allowed everywhere else, and nothing may run forever.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
