package dojo;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

/** Masks personal data for callers without the pii:read scope; never changes its input. */
public final class PiiRedactor {
    private PiiRedactor() {
    }

    public static Map<String, Object> redact(Map<String, Object> record, Map<String, PiiKind> classification, Set<String> scopes) {
        Map<String, Object> out = new LinkedHashMap<>();
        boolean full = scopes.contains("pii:read");
        record.forEach((field, value) -> {
            PiiKind kind = classification.get(field);
            if (full || kind == null || value == null) {
                out.put(field, value);
            } else if (kind != PiiKind.SECRET) {
                out.put(field, mask(kind, value.toString()));
            }
        });
        return out;
    }

    private static String mask(PiiKind kind, String value) {
        return switch (kind) {
            case EMAIL -> {
                int at = value.indexOf('@');
                yield at <= 0 ? "***" : value.charAt(0) + "***" + value.substring(at);
            }
            case PHONE -> {
                String digits = value.replaceAll("\\D", "");
                yield digits.length() < 4 ? "***" : "***" + digits.substring(digits.length() - 4);
            }
            case NAME -> value.isBlank() ? "***" : value.strip().charAt(0) + ".";
            case SECRET -> throw new IllegalStateException();
        };
    }
}
