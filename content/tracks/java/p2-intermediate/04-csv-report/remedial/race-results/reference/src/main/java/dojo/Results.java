package dojo;

import java.util.ArrayList;
import java.util.List;

/** Reads the file of the timing chip. */
public final class Results {
    private Results() {}

    /** The runs in input order, or a BadResultException for the first bad line. */
    public static List<Run> parse(String text) {
        List<Run> runs = new ArrayList<>();
        int number = 0;
        for (String line : text.lines().toList()) {
            number++;
            if (!line.isBlank()) {
                runs.add(run(number, line));
            }
        }
        return runs;
    }

    private static Run run(int number, String line) {
        String[] fields = line.split(";", -1);
        if (fields.length != 3) {
            throw new BadResultException(number, "expected 3 fields but found " + fields.length, null);
        }
        String runner = fields[0].strip();
        String club = fields[1].strip();
        if (runner.isEmpty() || club.isEmpty()) {
            throw new BadResultException(number, "missing runner or club", null);
        }
        return new Run(runner, club, seconds(number, fields[2].strip()));
    }

    private static int seconds(int number, String time) {
        String reason = "bad time '" + time + "'";
        String[] parts = time.split(":", -1);
        if (parts.length != 2) {
            throw new BadResultException(number, reason, null);
        }
        try {
            int minutes = Integer.parseInt(parts[0]);
            int seconds = Integer.parseInt(parts[1]);
            if (minutes < 0 || seconds < 0 || seconds > 59) {
                throw new BadResultException(number, reason, null);
            }
            return minutes * 60 + seconds;
        } catch (NumberFormatException e) {
            throw new BadResultException(number, reason, e);
        }
    }
}
