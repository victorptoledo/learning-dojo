package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.time.DateTimeException;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class FlightLogGradingTest {
    private record Snack(@Column("name") String name, int secret, @Column("price in cents") Integer cents) {}

    @TempDir
    Path folder;

    private static Flight flight(String from, String departs, String to, String arrives) {
        return new Flight("X1", ZoneId.of(from), LocalDateTime.parse(departs), ZoneId.of(to),
                LocalDateTime.parse(arrives));
    }

    private Path file(String text) throws IOException {
        return Files.writeString(folder.resolve("flights.txt"), text);
    }

    private static List<String> names(Path folder) throws IOException {
        try (var files = Files.list(folder)) {
            return files.map(path -> path.getFileName().toString()).sorted().toList();
        }
    }

    @Test
    void clock_changes_count() {
        String lisbon = "Europe/Lisbon";
        assertEquals(420, Flights.minutes(flight(lisbon, "2026-03-28T23:00", lisbon, "2026-03-29T07:00")));
        assertEquals(540, Flights.minutes(flight(lisbon, "2026-10-24T23:00", lisbon, "2026-10-25T07:00")));
    }

    @Test
    void a_flight_may_land_on_another_day() {
        var toHawaii = flight("Asia/Tokyo", "2026-05-02T00:10", "Pacific/Honolulu", "2026-05-01T12:30");
        assertEquals(-1, Flights.daysLater(toHawaii));
        assertEquals(440, Flights.minutes(toHawaii));
        assertEquals(1, Flights.daysLater(flight("UTC", "2026-05-31T23:50", "UTC", "2026-06-01T00:10")));
        assertEquals(0, Flights.daysLater(flight("UTC", "2026-05-31T00:00", "UTC", "2026-05-31T23:59")));
    }

    @Test
    void reads_a_file() throws IOException {
        var flights = Flights.read(file("# summer\n\nA1,UTC,2026-07-01T10:00,UTC,2026-07-01T11:00\n"
                + "B2,Asia/Tokyo,2026-07-02T10:00,UTC,2026-07-02T11:00\n"));
        assertEquals(List.of("A1", "B2"), flights.stream().map(Flight::code).toList());
        assertEquals(ZoneId.of("Asia/Tokyo"), flights.get(1).from());
    }

    @Test
    void names_the_bad_line() throws IOException {
        String good = "A1,UTC,2026-07-01T10:00,UTC,2026-07-01T11:00\n";
        Path badTime = file(good + "\nB2,UTC,10:00,UTC,2026-07-02T11:00\n");
        var e = assertThrows(IllegalArgumentException.class, () -> Flights.read(badTime));
        assertEquals("line 3: B2,UTC,10:00,UTC,2026-07-02T11:00", e.getMessage());
        assertInstanceOf(DateTimeException.class, e.getCause());
        Path badZone = file("B2,Mars/Base,2026-07-02T10:00,UTC,2026-07-02T11:00");
        assertThrows(IllegalArgumentException.class, () -> Flights.read(badZone));
        Path tooShort = file("B2,UTC");
        var missing = assertThrows(IllegalArgumentException.class, () -> Flights.read(tooShort));
        assertEquals("line 1: B2,UTC", missing.getMessage());
        assertNull(missing.getCause());
    }

    @Test
    void a_missing_file() {
        assertThrows(NoSuchFileException.class, () -> Flights.read(folder.resolve("none.txt")));
    }

    @Test
    void writes_only_the_annotated_columns() throws IOException {
        Path target = folder.resolve("snacks.csv");
        Csv.write(target, Snack.class, List.of(new Snack("tea", 1, 250), new Snack(null, 2, null)));
        assertEquals("name,price in cents\ntea,250\n,\n", Files.readString(target));
        Csv.write(target, Snack.class, List.of());
        assertEquals("name,price in cents\n", Files.readString(target));
    }

    @Test
    void quotes_special_values() throws IOException {
        Path target = folder.resolve("snacks.csv");
        Csv.write(target, Snack.class,
                List.of(new Snack("say \"hi\"", 1, 1), new Snack("a,b", 1, 2), new Snack("a\nb", 1, 3)));
        assertEquals("name,price in cents\n\"say \"\"hi\"\"\",1\n\"a,b\",2\n\"a\nb\",3\n", Files.readString(target));
    }

    @Test
    void writes_flights_that_can_be_read_again() throws IOException {
        var flights = List.of(flight("Europe/Lisbon", "2026-07-01T10:15", "America/Sao_Paulo", "2026-07-01T16:30"));
        Path target = folder.resolve("out/deep/flights.csv");
        Csv.write(target, Flight.class, flights);
        String text = Files.readString(target);
        assertEquals("code,from,departs,to,arrives", text.lines().findFirst().orElseThrow());
        assertEquals(flights, Flights.read(file("#" + text)));
    }

    @Test
    void replaces_the_file_and_leaves_nothing_behind() throws IOException {
        Path target = Files.writeString(folder.resolve("snacks.csv"), "old");
        Path other = Files.createLink(folder.resolve("other.csv"), target);
        Csv.write(target, Snack.class, List.of());
        assertEquals("old", Files.readString(other), "write a temporary file and move it: do not edit in place");
        assertEquals(List.of("other.csv", "snacks.csv"), names(folder));
    }

    @Test
    void a_failed_move_leaves_nothing_behind() throws IOException {
        Path target = Files.createDirectories(folder.resolve("snacks.csv/in the way")).getParent();
        assertThrows(IOException.class, () -> Csv.write(target, Snack.class, List.of()));
        assertEquals(List.of("snacks.csv"), names(folder));
    }
}
