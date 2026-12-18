package dojo.quotes.domain;

import java.util.Comparator;
import java.util.List;
import java.util.OptionalLong;
import java.util.stream.Stream;

/** Plain Java: no framework annotation, so it can be tested and reused without Spring. */
public final class QuoteService {
    private final List<CarrierRates> carriers;

    public QuoteService(List<CarrierRates> carriers) {
        this.carriers = List.copyOf(carriers);
    }

    /** The cheapest quote; on a tie, the carrier whose name comes first. */
    public Quote cheapest(Parcel parcel) {
        return carriers.stream()
                .flatMap(carrier -> {
                    OptionalLong price = carrier.priceCents(parcel);
                    return price.isPresent() ? Stream.of(new Quote(carrier.name(), price.getAsLong())) : Stream.empty();
                })
                .min(Comparator.comparingLong(Quote::priceCents).thenComparing(Quote::carrier))
                .orElseThrow(() -> new NoCarrierAvailable(parcel));
    }

    public int carrierCount() {
        return carriers.size();
    }
}
