package dojo;

import java.time.LocalDate;

/** The words of the mail. */
public class Greeting {
    public static String textFor(Person person, LocalDate today) {
        int age = today.getYear() - person.born().getYear();
        return "Happy birthday, " + person.name() + "! You are " + age + " today.";
    }
}
