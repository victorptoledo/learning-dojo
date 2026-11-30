package dojo.apilint;

import java.io.IOException;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** The linter from the terminal: `lint FILE [--strict]`, with severities from `.apilint`. */
public final class LintCommand {

    /** Every rule and its default severity, in the order the linter checks them. */
    public static final Map<String, String> RULES = defaults();

    private LintCommand() {
    }

    private static Map<String, String> defaults() {
        Map<String, String> rules = new LinkedHashMap<>();
        for (String rule : List.of("syntax", "no-verbs", "duplicate-route", "success", "get-status", "post-create",
                "delete-status", "not-found", "problem-details")) {
            rules.put(rule, "error");
        }
        for (String rule : List.of("trailing-slash", "file-extension", "kebab-case", "plural-collections",
                "param-name", "nesting", "pagination")) {
            rules.put(rule, "warning");
        }
        return Map.copyOf(rules);
    }

    public static void main(String[] args) {
        System.exit(run(args, System.out, System.err));
    }

    public static int run(String[] args, PrintStream out, PrintStream err) {
        boolean strict = args.length == 3 && args[2].equals("--strict");
        if (!(args.length == 2 || strict) || !args[0].equals("lint")) {
            err.println("usage: lint FILE [--strict]");
            return 2;
        }
        Path file = Path.of(args[1]);
        String spec;
        try {
            spec = Files.readString(file, StandardCharsets.UTF_8);
        } catch (IOException e) {
            err.println("error: cannot read " + args[1]);
            return 2;
        }
        Map<String, String> severity = new LinkedHashMap<>(RULES);
        Path parent = file.toAbsolutePath().getParent();
        Path config = parent.resolve(".apilint");
        if (Files.isRegularFile(config)) {
            try {
                List<String> lines = Files.readAllLines(config, StandardCharsets.UTF_8);
                for (int i = 0; i < lines.size(); i++) {
                    String line = lines.get(i).strip();
                    if (line.isEmpty() || line.startsWith("#")) {
                        continue;
                    }
                    String[] words = line.split("\\s+");
                    if (words.length != 2 || !List.of("off", "warning", "error").contains(words[0])) {
                        err.println("error: .apilint line " + (i + 1) + ": expected 'off|warning|error RULE'");
                        return 2;
                    }
                    if (!RULES.containsKey(words[1])) {
                        err.println("error: .apilint line " + (i + 1) + ": unknown rule '" + words[1] + "'");
                        return 2;
                    }
                    severity.put(words[1], words[0]);
                }
            } catch (IOException e) {
                err.println("error: cannot read .apilint");
                return 2;
            }
        }
        int errors = 0;
        int warnings = 0;
        for (Finding finding : ApiLinter.lint(spec)) {
            String level = severity.getOrDefault(finding.rule(), "error");
            if (level.equals("off")) {
                continue;
            }
            if (level.equals("error")) {
                errors++;
            } else {
                warnings++;
            }
            out.println(args[1] + ":" + finding.line() + ": " + level + ": " + finding.rule() + ": " + finding.message());
        }
        out.println(errors + " errors, " + warnings + " warnings");
        return errors > 0 || (strict && warnings > 0) ? 1 : 0;
    }
}
