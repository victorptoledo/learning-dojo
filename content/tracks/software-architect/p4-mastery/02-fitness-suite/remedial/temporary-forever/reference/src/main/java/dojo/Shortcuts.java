package dojo;

import java.time.DateTimeException;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Finds shortcuts that live too long. */
public class Shortcuts {
    private static final Pattern COMMENT = Pattern.compile("(?:[^\"/]|\"(?:[^\"\\\\]|\\\\.)*\"|/(?!/))*//(.*)");
    private static final Pattern FORM = Pattern.compile(
            "\\s*TEMPORARY\\s+until\\s+(\\d{4}-\\d{2}-\\d{2})\\s*\\(\\s*ADR-(\\d{1,6})\\s*,\\s*([^,()]*[^,()\\s])\\s*\\)\\s*:\\s*(\\S.*?)\\s*");
    private static final Pattern MARK = Pattern.compile("\\bTEMPORARY\\b");

    private final LocalDate today;
    private final int warnDays;

    public Shortcuts(LocalDate today, int warnDays) {
        this.today = today;
        this.warnDays = warnDays;
    }

    public List<Shortcut> find(String file, String source) {
        List<Shortcut> found = new ArrayList<>();
        List<String> lines = source.lines().toList();
        for (int i = 0; i < lines.size(); i++) {
            parse(file, i + 1, lines.get(i)).ifPresent(found::add);
        }
        return found;
    }

    private static Optional<Shortcut> parse(String file, int line, String text) {
        Matcher comment = COMMENT.matcher(text);
        if (!comment.matches() || !MARK.matcher(comment.group(1)).find()) {
            return Optional.empty();
        }
        Matcher parts = FORM.matcher(comment.group(1));
        if (parts.matches()) {
            try {
                return Optional.of(new Shortcut(file, line, LocalDate.parse(parts.group(1)), Integer.parseInt(parts.group(2)), parts.group(3), parts.group(4)));
            } catch (DateTimeException e) {
                // It ends like a wrong form.
            }
        }
        throw new IllegalArgumentException(file + ":" + line + ": write \"// TEMPORARY until YYYY-MM-DD (ADR-N, owner): reason\"");
    }

    public Report check(Map<String, String> files, Set<Integer> decisions) {
        Report report = new Report(new ArrayList<>(), new ArrayList<>());
        new TreeMap<>(files).forEach((file, source) -> {
            List<String> lines = source.lines().toList();
            for (int i = 0; i < lines.size(); i++) {
                try {
                    parse(file, i + 1, lines.get(i)).ifPresent(shortcut -> check(shortcut, decisions, report));
                } catch (IllegalArgumentException e) {
                    report.errors().add(e.getMessage());
                }
            }
        });
        return report;
    }

    private void check(Shortcut shortcut, Set<Integer> decisions, Report report) {
        String place = shortcut.file() + ":" + shortcut.line() + ": ";
        long days = ChronoUnit.DAYS.between(today, shortcut.until());
        if (days < 0) {
            report.errors().add(place + "over since " + shortcut.until() + ", ask " + shortcut.owner());
        } else if (days <= warnDays) {
            report.warnings().add(place + "ends in " + days + " days, ask " + shortcut.owner());
        }
        if (!decisions.contains(shortcut.adr())) {
            report.errors().add(place + "there is no ADR-" + shortcut.adr());
        }
    }
}
