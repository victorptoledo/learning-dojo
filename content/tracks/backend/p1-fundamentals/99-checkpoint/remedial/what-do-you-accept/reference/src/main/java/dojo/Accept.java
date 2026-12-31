package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Finds the format that a client likes best. */
public class Accept {
    private static final String NAME = "[a-z0-9!#$&^_.+-]+";
    private static final Pattern TYPE = Pattern.compile("\\*/\\*|" + NAME + "/(?:\\*|" + NAME + ")");
    private static final Pattern WEIGHT = Pattern.compile("q\\s*=\\s*(.*)");
    private static final Pattern NUMBER = Pattern.compile("0(?:\\.[0-9]{0,3})?|1(?:\\.0{0,3})?");

    private record Part(String type, double weight) {
        /** 2 for text/csv, 1 for text/*, 0 for everything, -1 when it does not fit. */
        int exactness(String offered) {
            if (type.equals(offered)) {
                return 2;
            }
            if (type.equals("*/*")) {
                return 0;
            }
            return type.endsWith("/*") && offered.startsWith(type.substring(0, type.length() - 1)) ? 1 : -1;
        }
    }

    public static Optional<String> choose(String header, List<String> offered) {
        if (header == null || header.isBlank()) {
            return offered.stream().findFirst();
        }
        List<Part> parts = parse(header);
        String best = null;
        double bestWeight = 0;
        for (String type : offered) {
            double weight = weight(parts, type.toLowerCase(Locale.ROOT));
            if (weight > bestWeight) {
                best = type;
                bestWeight = weight;
            }
        }
        return Optional.ofNullable(best);
    }

    private static double weight(List<Part> parts, String type) {
        int exactness = parts.stream().mapToInt(part -> part.exactness(type)).max().orElse(-1);
        return exactness < 0 ? 0 : parts.stream().filter(part -> part.exactness(type) == exactness).mapToDouble(Part::weight).max().orElse(0);
    }

    private static List<Part> parse(String header) {
        List<Part> parts = new ArrayList<>();
        for (String text : header.toLowerCase(Locale.ROOT).split(",")) {
            String[] pieces = text.split(";");
            String type = pieces.length == 0 ? "" : pieces[0].strip();
            Optional<Double> weight = weightOf(pieces);
            if (TYPE.matcher(type).matches() && weight.isPresent()) {
                parts.add(new Part(type, weight.get()));
            }
        }
        return parts;
    }

    /** Empty when the weight makes no sense. */
    private static Optional<Double> weightOf(String[] pieces) {
        for (int i = 1; i < pieces.length; i++) {
            Matcher weight = WEIGHT.matcher(pieces[i].strip());
            if (weight.matches()) {
                return NUMBER.matcher(weight.group(1)).matches() ? Optional.of(Double.valueOf(weight.group(1))) : Optional.empty();
            }
        }
        return Optional.of(1.0);
    }
}
