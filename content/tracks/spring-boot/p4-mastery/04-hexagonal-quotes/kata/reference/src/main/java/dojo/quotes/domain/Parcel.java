package dojo.quotes.domain;

import java.util.Objects;

public record Parcel(int weightGrams, String zone) {
    public Parcel {
        if (weightGrams <= 0) {
            throw new IllegalArgumentException("weightGrams must be positive, was " + weightGrams);
        }
        Objects.requireNonNull(zone, "zone");
    }
}
