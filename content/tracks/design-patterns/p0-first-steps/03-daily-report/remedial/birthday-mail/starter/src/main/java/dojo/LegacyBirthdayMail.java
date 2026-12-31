package dojo;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.List;

/** The old code. It works, but only a birthday can test it. */
public class LegacyBirthdayMail {
    private static final List<Person> PEOPLE = List.of(
            new Person("Ada", "ada@dojo.example", LocalDate.of(1990, 12, 10)),
            new Person("Leo", "leo@dojo.example", LocalDate.of(2000, 2, 29)));

    public static void send() {
        LocalDate today = LocalDate.now();
        for (Person person : PEOPLE) {
            LocalDate day = person.born().withYear(2000);
            if (day.getMonthValue() == 2 && day.getDayOfMonth() == 29 && !today.isLeapYear()) {
                day = LocalDate.of(2000, 2, 28);
            }
            if (day.getMonth() == today.getMonth() && day.getDayOfMonth() == today.getDayOfMonth()) {
                long age = today.getYear() - person.born().getYear();
                System.out.println("To: " + person.email());
                System.out.println("Happy birthday, " + person.name() + "! You are " + age + " today.");
            }
        }
        System.out.println("checked " + PEOPLE.size() + " people, " + ChronoUnit.DAYS.between(today, today.plusDays(1)) + " day");
    }
}
