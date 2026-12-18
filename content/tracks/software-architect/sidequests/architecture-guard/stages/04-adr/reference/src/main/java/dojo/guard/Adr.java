package dojo.guard;

import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** An architecture decision record, read from its Markdown header. See README.md. */
public record Adr(int number, String title, LocalDate date, String status, List<Integer> supersedes) {

    public static final List<String> STATUSES = List.of("Proposed", "Accepted", "Rejected", "Deprecated", "Superseded");

    private static final Pattern HEADING = Pattern.compile("# (\\d+)\\. (.+)");

    public Adr {
        supersedes = List.copyOf(supersedes);
    }

    public static Adr parse(String markdown) {
        String[] lines = markdown.strip().split("\\R");
        Matcher heading = HEADING.matcher(lines[0].strip());
        if (!heading.matches()) {
            throw new IllegalArgumentException("an ADR starts with '# <number>. <title>'");
        }
        LocalDate date = null;
        String status = null;
        List<Integer> supersedes = new ArrayList<>();
        for (int i = 1; i < lines.length; i++) {
            String line = lines[i].strip();
            if (line.isEmpty()) {
                break;
            }
            int colon = line.indexOf(':');
            if (colon < 0) {
                throw new IllegalArgumentException("not a header field: " + line);
            }
            String key = line.substring(0, colon).strip();
            String value = line.substring(colon + 1).strip();
            switch (key) {
                case "Date" -> {
                    try {
                        date = LocalDate.parse(value);
                    } catch (DateTimeParseException e) {
                        throw new IllegalArgumentException("bad date " + value, e);
                    }
                }
                case "Status" -> {
                    if (!STATUSES.contains(value)) {
                        throw new IllegalArgumentException("unknown status " + value);
                    }
                    status = value;
                }
                case "Supersedes" -> {
                    for (String n : value.split(",")) {
                        supersedes.add(Integer.parseInt(n.strip()));
                    }
                }
                default -> throw new IllegalArgumentException("unknown field " + key);
            }
        }
        if (date == null || status == null) {
            throw new IllegalArgumentException("an ADR needs a Date and a Status");
        }
        return new Adr(Integer.parseInt(heading.group(1)), heading.group(2).strip(), date, status, supersedes);
    }
}
