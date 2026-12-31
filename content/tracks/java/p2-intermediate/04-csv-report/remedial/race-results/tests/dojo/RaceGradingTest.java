package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.OptionalDouble;
import org.junit.jupiter.api.Test;

class RaceGradingTest {
    private static final List<Run> RUNS = List.of(
            new Run("Grace", "Owls", 1199), new Run("Ada", "Owls", 1265),
            new Run("Alan", "Foxes", 1187), new Run("Edsger", "Bats", 1199));

    private static BadResultException bad(String text) {
        return assertThrows(BadResultException.class, () -> Results.parse(text), text);
    }

    @Test
    void trims_fields_and_skips_blank_lines() {
        assertEquals(List.of(new Run("Ada", "Owls", 1265), new Run("Alan", "Foxes", 0)),
                Results.parse("\n Ada ; Owls ; 21:05 \n   \nAlan;Foxes;0:00\n"));
        assertEquals(List.of(), Results.parse(""));
    }

    @Test
    void blank_lines_count_in_the_line_number() {
        var e = bad("Ada;Owls;21:05\n\nAlan;Foxes\nbad");
        assertEquals("line 3: expected 3 fields but found 2", e.getMessage());
        assertEquals(3, e.line());
    }

    @Test
    void every_field_counts() {
        assertEquals("line 1: expected 3 fields but found 4", bad("Ada;Owls;21:05;").getMessage());
        assertEquals("line 1: missing runner or club", bad(" ;Owls;21:05").getMessage());
        assertEquals("line 1: missing runner or club", bad("Ada;;21:05").getMessage());
    }

    @Test
    void bad_times() {
        for (String time : List.of("", "21", "21:60", "21:5:1", "-1:30", "1:-3")) {
            var e = bad("Ada;Owls;" + time);
            assertEquals("line 1: bad time '" + time + "'", e.getMessage());
        }
        assertNull(bad("Ada;Owls;21:75").getCause());
    }

    @Test
    void a_number_problem_is_the_cause() {
        var e = bad("Ada;Owls;x:05");
        assertEquals("line 1: bad time 'x:05'", e.getMessage());
        assertInstanceOf(NumberFormatException.class, e.getCause());
    }

    @Test
    void the_podium_breaks_ties_by_name() {
        assertEquals(List.of("Alan", "Edsger", "Grace"), Report.podium(RUNS, 3));
        assertEquals(4, Report.podium(RUNS, 10).size());
        assertEquals(List.of(), Report.podium(RUNS, 0));
    }

    @Test
    void the_best_time_of_each_club() {
        assertEquals("{Bats=1199, Foxes=1187, Owls=1199}", Report.bestByClub(RUNS).toString());
    }

    @Test
    void the_average() {
        assertEquals(1212.5, Report.averageSeconds(RUNS).orElseThrow(), 1e-9);
        assertEquals(OptionalDouble.empty(), Report.averageSeconds(List.of()));
    }

    @Test
    void clubs_with_enough_runners() {
        assertEquals(List.of("Owls"), Report.clubsWith(RUNS, 2));
        assertEquals(List.of("Bats", "Foxes", "Owls"), Report.clubsWith(RUNS, 1));
        assertEquals(List.of(), Report.clubsWith(RUNS, 3));
    }
}
