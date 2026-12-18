package dojo;

import java.util.Map;

/** The anti-corruption layer between the legacy order system and the new checkout. */
public final class LegacyOrderTranslator {
    private LegacyOrderTranslator() {
    }

    public static Order translate(Map<String, String> legacy) {
        OrderStatus status = legacy.get("STAT_CD").equals("A") ? OrderStatus.OPEN : OrderStatus.CLOSED;
        return new Order(legacy.get("ORD_ID"), legacy.get("CUST_NM"), status, Long.parseLong(legacy.get("AMT")));
    }
}
