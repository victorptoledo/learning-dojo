package dojo;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.DateTimeException;
import java.time.Duration;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;

/** Reads and measures flights. */
public final class Flights {
    private Flights() {}

    /** The real duration in minutes. */
    public static long minutes(Flight flight) {
        return Duration.between(flight.departs().atZone(flight.from()), flight.arrives().atZone(flight.to()))
                .toMinutes();
    }

    /** The calendar days from the departure date to the arrival date. */
    public static long daysLater(Flight flight) {
        return ChronoUnit.DAYS.between(flight.departs().toLocalDate(), flight.arrives().toLocalDate());
    }

    /** The flights in the file, in order. */
    public static List<Flight> read(Path file) throws IOException {
        List<Flight> flights = new ArrayList<>();
        try (var reader = Files.newBufferedReader(file)) {
            int number = 0;
            String line;
            while ((line = reader.readLine()) != null) {
                number++;
                if (!line.isBlank() && !line.startsWith("#")) {
                    flights.add(flight(number, line));
                }
            }
        }
        return flights;
    }

    private static Flight flight(int number, String line) {
        String message = "line " + number + ": " + line;
        String[] fields = line.split(",", -1);
        if (fields.length != 5) {
            throw new IllegalArgumentException(message);
        }
        try {
            return new Flight(fields[0], ZoneId.of(fields[1]), LocalDateTime.parse(fields[2]),
                    ZoneId.of(fields[3]), LocalDateTime.parse(fields[4]));
        } catch (DateTimeException e) {
            throw new IllegalArgumentException(message, e);
        }
    }
}
