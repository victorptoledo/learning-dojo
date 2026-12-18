package dojo.quotes.adapters;

import dojo.quotes.domain.CarrierRates;
import dojo.quotes.domain.Parcel;
import java.util.OptionalLong;
import java.util.Set;

public class TableRates implements CarrierRates {
    private final String name;
    private final long baseCents;
    private final long perKgCents;
    private final int maxGrams;

    public TableRates(String name, long baseCents, long perKgCents, int maxGrams, Set<String> zones) {
        this.name = name;
        this.baseCents = baseCents;
        this.perKgCents = perKgCents;
        this.maxGrams = maxGrams;
    }

    @Override
    public String name() {
        return name;
    }

    @Override
    public OptionalLong priceCents(Parcel parcel) {
        if (parcel.weightGrams() >= maxGrams) {
            return OptionalLong.empty();
        }
        return OptionalLong.of(baseCents + perKgCents * (parcel.weightGrams() / 1000));
    }
}
