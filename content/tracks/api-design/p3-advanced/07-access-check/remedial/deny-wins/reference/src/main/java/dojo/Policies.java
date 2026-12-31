package dojo;

import dojo.Rule.Effect;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;
import java.util.stream.Stream;
import java.util.regex.Pattern;

/** Decides with rules that allow and deny. */
public class Policies {
    private final List<Rule> rules;

    public Policies(List<Rule> rules) {
        this.rules = List.copyOf(rules);
    }

    public Decision check(Request request) {
        Optional<Rule> deny = first(Effect.DENY, request);
        if (deny.isPresent()) {
            return new Decision(false, deny.get().name());
        }
        return first(Effect.ALLOW, request)
                .map(rule -> new Decision(true, rule.name()))
                .orElse(new Decision(false, "no rule"));
    }

    private Optional<Rule> first(Effect effect, Request request) {
        return rules.stream().filter(rule -> rule.effect() == effect && fits(rule, request)).findFirst();
    }

    private static boolean fits(Rule rule, Request request) {
        return rule.users().stream().anyMatch(pattern -> regex(pattern).matcher(request.user()).matches())
                && rule.actions().stream().anyMatch(pattern -> regex(pattern).matcher(request.action()).matches())
                && rule.resources().stream().anyMatch(pattern -> resource(pattern, request.user()).matcher(request.resource()).matches())
                && request.facts().entrySet().containsAll(rule.facts().entrySet());
    }

    private static Pattern regex(String pattern) {
        return Pattern.compile(source(pattern), Pattern.DOTALL);
    }

    private static Pattern resource(String pattern, String user) {
        // Cut at {user} first: the name is always a plain text.
        String source = Stream.of(pattern.split("\\{user}", -1)).map(Policies::source).collect(Collectors.joining(Pattern.quote(user)));
        return Pattern.compile(source, Pattern.DOTALL);
    }

    private static String source(String pattern) {
        return Stream.of(pattern.split("\\*", -1)).map(Pattern::quote).collect(Collectors.joining(".*"));
    }
}
