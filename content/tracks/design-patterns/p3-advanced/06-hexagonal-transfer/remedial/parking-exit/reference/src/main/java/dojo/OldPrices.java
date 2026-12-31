package dojo;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** The adapter: translates the old system into rates. */
public class OldPrices implements Prices {
    private static final Pattern RATE = Pattern.compile("RATE\\|([0-9]+)\\|EUR\\|MAX([0-9]+)");

    private final OldPriceSystem system;

    public OldPrices(OldPriceSystem system) {
        this.system = system;
    }

    @Override
    public Rate rateOf(String zone) {
        String answer = system.query("ZONE=" + zone);
        if ("ERR|404".equals(answer)) {
            throw new UnknownZoneException(zone);
        }
        Matcher parts = RATE.matcher(String.valueOf(answer));
        if (!parts.matches()) {
            throw new IllegalStateException("strange answer: " + answer);
        }
        long perHour = Long.parseLong(parts.group(1));
        long mostEuros = Long.parseLong(parts.group(2));
        return new Rate(perHour, mostEuros == 0 ? 24 * perHour : mostEuros * 100);
    }
}
