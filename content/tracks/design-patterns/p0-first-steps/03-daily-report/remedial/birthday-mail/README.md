# The Birthday Mail

Practice for *Split the Daily Report*. `LegacyBirthdayMail.send()` greets everybody who has a birthday today. It works, and nobody can test it: it asks the computer for the date, knows where the people are stored and prints the mails itself.

Write the same thing as three small pieces. Leave the old class where it is, to compare.

| Type | What it does |
| --- | --- |
| `interface People` | `List<Person> all()` (done) |
| `interface Outbox` | `void send(String to, String text)` (done) |
| `Greeting` | `static String textFor(Person person, LocalDate today)`: only the words |
| `BirthdayMail(People people, Clock clock, Outbox outbox)` | `int send()`: finds the people of today, sends one mail to each and returns how many |

The rules stay the same:

- the text is `Happy birthday, Ada! You are 36 today.`;
- a person who was born on 29 February celebrates on **28 February** when the year has no 29th;
- the people get their mail in the order of `all()`.

`BirthdayMail` gets everything it needs in its constructor. It never says `LocalDate.now()` without the clock, `System.out` or `new` for one of its helpers. Then each class has one reason to change: the words, the storage, the way to send, or the rule about the day.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
