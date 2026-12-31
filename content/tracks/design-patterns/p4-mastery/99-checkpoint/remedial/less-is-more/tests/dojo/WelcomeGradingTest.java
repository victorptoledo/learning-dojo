package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.reflect.Modifier;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import org.junit.jupiter.api.Test;

class WelcomeGradingTest {
    @Test
    void every_hour_of_the_day() {
        for (int hour = 0; hour < 24; hour++) {
            String expected = hour >= 5 && hour < 12 ? "Good morning" : hour >= 12 && hour < 18 ? "Good afternoon" : "Good evening";
            assertEquals(expected + ", Ada!", Welcome.text("Ada", hour), "at " + hour);
        }
    }

    @Test
    void names_with_nothing_in_them() {
        assertEquals("Good morning!", Welcome.text(null, 8));
        assertEquals("Good morning!", Welcome.text("", 8));
        assertEquals("Good morning!", Welcome.text(" \t", 8));
        assertEquals("Good morning, Ada Lovelace!", Welcome.text("  Ada Lovelace ", 8));
    }

    @Test
    void hours_that_do_not_exist() {
        assertEquals("Good evening, Ada!", Welcome.text("Ada", 24));
        assertEquals("Good morning, Ada!", Welcome.text("Ada", 30));
        assertEquals("Good evening, Ada!", Welcome.text("Ada", -1));
        assertEquals("Good afternoon, Ada!", Welcome.text("Ada", -10));
    }

    @Test
    void nothing_that_is_not_needed() throws Exception {
        assertEquals("Good morning, Ada!", Welcome.text("Ada", 8));
        assertEquals(0, Welcome.class.getDeclaredClasses().length, "no other types");
        assertEquals(0, Welcome.class.getInterfaces().length);
        assertTrue(Arrays.stream(Welcome.class.getDeclaredMethods()).allMatch(m -> Modifier.isStatic(m.getModifiers())));
        assertTrue(Arrays.stream(Welcome.class.getDeclaredFields()).allMatch(f -> Modifier.isStatic(f.getModifiers()) && Modifier.isFinal(f.getModifiers())));
        String code = Files.readString(Path.of("src/main/java/dojo/Welcome.java"));
        long lines = code.lines().map(String::strip).filter(l -> !l.isEmpty() && !l.startsWith("//") && !l.startsWith("/*") && !l.startsWith("*")).count();
        assertTrue(lines <= 25, lines + " lines");
        assertTrue(!code.contains("LegacyWelcome"), "write it without the old code");
    }
}
