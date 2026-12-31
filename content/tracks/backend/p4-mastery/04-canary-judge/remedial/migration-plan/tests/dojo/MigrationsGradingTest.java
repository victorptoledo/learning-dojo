package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;

import dojo.Migrations.Plan;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class MigrationsGradingTest {
    /** Files whose text is their own name. */
    static Map<String, String> files(String... names) {
        Map<String, String> files = new HashMap<>();
        for (String name : names) {
            files.put(name, name);
        }
        return files;
    }

    /** "2=V2__b.sql" ran as version 2 with the text of this file. */
    static List<Applied> history(String... entries) {
        return Stream.of(entries).map(e -> e.split("=")).map(e -> new Applied(e[0], Migrations.checksum(e[1]))).toList();
    }

    static void pending(Plan plan, String... names) {
        assertEquals(new Plan(List.of(names), List.of()), plan);
    }

    static void problems(Plan plan, String... problems) {
        assertEquals(new Plan(List.of(), List.of(problems)), plan);
    }

    @Test
    void checksums() {
        assertEquals(0xCBF43926L, Migrations.checksum("123456789"));
        assertEquals(Migrations.checksum("a\nb\n"), Migrations.checksum("a\r\nb\r\n"));
        assertNotEquals(Migrations.checksum("ü"), Migrations.checksum("?"));
    }

    @Test
    void versions_are_numbers() {
        pending(Migrations.plan(files("V10__a.sql", "V9__b.sql", "V2.1__c.sql", "V2__d.sql", "V2.10__e.sql", "V2.9__f.sql", "V1.99__g.sql"), List.of()),
                "V1.99__g.sql", "V2__d.sql", "V2.1__c.sql", "V2.9__f.sql", "V2.10__e.sql", "V9__b.sql", "V10__a.sql");
        pending(Migrations.plan(files("V20301231235959__a.sql", "V99999999999999999999__b.sql"), List.of()), "V20301231235959__a.sql", "V99999999999999999999__b.sql");
        pending(Migrations.plan(Map.of(), List.of()));
    }

    @Test
    void what_has_run_does_not_run_again() {
        pending(Migrations.plan(files("V01__a.sql", "V2.0__b.sql", "V3__c.sql"), history("2=V2.0__b.sql", "1.0=V01__a.sql")), "V3__c.sql");
    }

    @Test
    void wrong_names() {
        problems(Migrations.plan(files("V1__ok.sql", "notes.sql", "V1_one.sql", "v2__a.sql", "V__a.sql", "V1.__a.sql", "V3__a b.sql", "V4__a.sql.bak", "V5__.sql"), List.of()),
                "bad name: V1.__a.sql", "bad name: V1_one.sql", "bad name: V3__a b.sql", "bad name: V4__a.sql.bak", "bad name: V5__.sql",
                "bad name: V__a.sql", "bad name: notes.sql", "bad name: v2__a.sql");
    }

    @Test
    void the_history_and_the_files_disagree() {
        problems(Migrations.plan(files("V1__a.sql", "V3__c.sql", "V4__d.sql", "V6__f.sql"), history("1=V1__a.sql", "2.0=x", "3=other", "5.1.0=y")),
                "version 2 is missing", "version 3 was changed after it ran", "version 4 comes too late", "version 5.1 is missing");
    }

    @Test
    void twice() {
        problems(Migrations.plan(files("V2__a.sql", "V02.0__b.sql", "V3__c.sql"), history("2=other")), "version 2 is there twice");
        problems(Migrations.plan(files("V1.1__a.sql", "V1.1__b.sql", "V1.1.0__c.sql"), history("9=x")), "version 1.1 is there twice", "version 9 is missing");
    }
}
