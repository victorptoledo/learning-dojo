package dojo.quotes.adapters;

import dojo.quotes.domain.CarrierRates;
import dojo.quotes.domain.Parcel;
import java.util.OptionalLong;
import java.util.Set;

/** An adapter: a carrier priced from a table in the configuration. */
public final class TableRates implements CarrierRates {
    private final String name;
    private final long baseCents;
    private final long perKgCents;
    private final int maxGrams;
    private final Set<String> zones;

    public TableRates(String name, long baseCents, long perKgCents, int maxGrams, Set<String> zones) {
        this.name = name;
        this.baseCents = baseCents;
        this.perKgCents = perKgCents;
        this.maxGrams = maxGrams;
        this.zones = Set.copyOf(zones);
    }

    @Override
    public String name() {
        return name;
    }

    @Override
    public OptionalLong priceCents(Parcel parcel) {
        if (parcel.weightGrams() > maxGrams || !zones.contains(parcel.zone())) {
            return OptionalLong.empty();
        }
        long startedKilos = (parcel.weightGrams() + 999L) / 1000L;
        return OptionalLong.of(baseCents + perKgCents * startedKilos);
    }
}
