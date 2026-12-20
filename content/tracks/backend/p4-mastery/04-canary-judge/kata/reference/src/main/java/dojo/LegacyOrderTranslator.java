package dojo;

import java.util.Map;

/**
 * The anti-corruption layer between the legacy order system and the new checkout: the legacy
 * codes, padding and number formats stop here and never leak into the new model.
 */
public final class LegacyOrderTranslator {
    private LegacyOrderTranslator() {
    }

    public static Order translate(Map<String, String> legacy) {
        String id = required(legacy, "ORD_ID").strip();
        String customer = required(legacy, "CUST_NM").strip();
        if (id.isEmpty()) {
            throw new LegacyDataException("ORD_ID is blank");
        }
        if (customer.isEmpty()) {
            throw new LegacyDataException("CUST_NM is blank");
        }
        return new Order(id, customer, status(required(legacy, "STAT_CD").strip()), amount(required(legacy, "AMT")));
    }

    private static String required(Map<String, String> legacy, String field) {
        String value = legacy.get(field);
        if (value == null) {
            throw new LegacyDataException(field + " is missing");
        }
        return value;
    }

    private static OrderStatus status(String code) {
        return switch (code) {
            case "A" -> OrderStatus.OPEN;
            case "C" -> OrderStatus.CLOSED;
            case "X" -> OrderStatus.CANCELLED;
            default -> throw new LegacyDataException("STAT_CD has an unknown code: " + code);
        };
    }

    /** Nine digits of cents, with a trailing minus for refunds: "000012345" or "000000500-". */
    private static long amount(String raw) {
        boolean negative = raw.endsWith("-");
        String digits = negative ? raw.substring(0, raw.length() - 1) : raw;
        if (!digits.matches("\\d{9}")) {
            throw new LegacyDataException("AMT is not nine digits of cents: " + raw);
        }
        long cents = Long.parseLong(digits);
        return negative ? -cents : cents;
    }
}
