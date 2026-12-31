package dojo;

import java.util.List;
import java.util.Map;

/** Plans which scripts must run. */
public class Migrations {
    public record Plan(List<String> pending, List<String> problems) {}

    public static long checksum(String text) {
        throw new UnsupportedOperationException("todo checksum");
    }

    public static Plan plan(Map<String, String> files, List<Applied> history) {
        throw new UnsupportedOperationException("todo plan");
    }
}
