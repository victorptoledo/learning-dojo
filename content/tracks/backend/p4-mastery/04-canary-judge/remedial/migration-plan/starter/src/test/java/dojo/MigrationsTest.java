package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class MigrationsTest {
    @Test
    void one_script_has_run_and_two_have_not() {
        var files = Map.of("V1__users.sql", "a", "V10__orders.sql", "c", "V9__emails.sql", "b");
        var plan = Migrations.plan(files, List.of(new Applied("1", Migrations.checksum("a"))));
        assertEquals(new Migrations.Plan(List.of("V9__emails.sql", "V10__orders.sql"), List.of()), plan);
    }
}
