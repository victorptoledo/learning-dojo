package dojo;

import java.time.Clock;
import java.time.LocalDate;

/** Finds the birthdays of today and sends the mails. */
public class BirthdayMail {
    private final People people;
    private final Clock clock;
    private final Outbox outbox;

    public BirthdayMail(People people, Clock clock, Outbox outbox) {
        this.people = people;
        this.clock = clock;
        this.outbox = outbox;
    }

    /** Sends one mail for each birthday and returns how many. */
    public int send() {
        LocalDate today = LocalDate.now(clock);
        int sent = 0;
        for (Person person : people.all()) {
            // withYear() turns 29 February into the 28th when the year is short.
            if (person.born().withYear(today.getYear()).equals(today)) {
                outbox.send(person.email(), Greeting.textFor(person, today));
                sent++;
            }
        }
        return sent;
    }
}
