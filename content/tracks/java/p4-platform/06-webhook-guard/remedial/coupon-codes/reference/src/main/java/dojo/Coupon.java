package dojo;

import java.util.Optional;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** The parts of a coupon code. */
public record Coupon(String name, int percent, String signature) {
    private static final Pattern CODE =
            Pattern.compile("(?<name>[A-Z]{3,10})-(?<percent>[1-9][0-9]?)-(?<signature>[0-9a-f]{8})");

    /** Reads a code such as SPRING-20-7f3a9c01, without checking the signature. */
    public static Optional<Coupon> parse(String code) {
        if (code == null) {
            return Optional.empty();
        }
        Matcher matcher = CODE.matcher(code);
        if (!matcher.matches()) {
            return Optional.empty();
        }
        return Optional.of(new Coupon(matcher.group("name"), Integer.parseInt(matcher.group("percent")),
                matcher.group("signature")));
    }
}
