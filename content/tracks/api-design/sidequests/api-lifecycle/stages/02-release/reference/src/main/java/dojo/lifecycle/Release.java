package dojo.lifecycle;

import java.util.ArrayList;
import java.util.List;

/** Turns a diff into a version number and a changelog. See README.md. */
public final class Release {

    public enum Bump { PATCH, MINOR, MAJOR }

    private Release() {}

    public static Bump requiredBump(List<Change> changes) {
        if (changes.stream().anyMatch(Change::breaking)) {
            return Bump.MAJOR;
        }
        if (changes.stream().anyMatch(Release::isAddition)) {
            return Bump.MINOR;
        }
        return Bump.PATCH;
    }

    public static String next(String version, List<Change> changes) {
        String[] parts = version.split("\\.");
        if (parts.length != 3 || !version.matches("\\d+\\.\\d+\\.\\d+")) {
            throw new IllegalArgumentException("not a version: " + version);
        }
        int major = Integer.parseInt(parts[0]);
        int minor = Integer.parseInt(parts[1]);
        int patch = Integer.parseInt(parts[2]);
        return switch (requiredBump(changes)) {
            case MAJOR -> (major + 1) + ".0.0";
            case MINOR -> major + "." + (minor + 1) + ".0";
            case PATCH -> major + "." + minor + "." + (patch + 1);
        };
    }

    public static String changelog(String version, List<Change> changes) {
        List<String> breaking = new ArrayList<>();
        List<String> added = new ArrayList<>();
        List<String> changed = new ArrayList<>();
        for (Change change : changes) {
            String line = "- " + change.where() + ": " + change.kind();
            if (change.breaking()) {
                breaking.add(line);
            } else if (isAddition(change)) {
                added.add(line);
            } else {
                changed.add(line);
            }
        }
        StringBuilder out = new StringBuilder("## " + version + "\n");
        section(out, "Breaking", breaking);
        section(out, "Added", added);
        section(out, "Changed", changed);
        if (changes.isEmpty()) {
            out.append("\nNo changes to the contract.\n");
        }
        return out.toString();
    }

    private static boolean isAddition(Change change) {
        return !change.breaking() && change.kind().endsWith("-added");
    }

    private static void section(StringBuilder out, String title, List<String> lines) {
        if (!lines.isEmpty()) {
            out.append("\n### ").append(title).append('\n');
            lines.forEach(line -> out.append(line).append('\n'));
        }
    }
}
