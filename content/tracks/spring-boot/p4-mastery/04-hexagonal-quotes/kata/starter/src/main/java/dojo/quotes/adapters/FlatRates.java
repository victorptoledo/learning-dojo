package dojo.quotes.adapters;

import dojo.quotes.domain.CarrierRates;
import dojo.quotes.domain.Parcel;
import java.util.OptionalLong;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

// TODO: this carrier is meant to be optional (quotes.flat.enabled).
@Component
public class FlatRates implements CarrierRates {
    private final long priceCents;

    public FlatRates(@Value("${quotes.flat.price-cents}") long priceCents) {
        this.priceCents = priceCents;
    }

    @Override
    public String name() {
        return "flat";
    }

    @Override
    public OptionalLong priceCents(Parcel parcel) {
        return OptionalLong.of(priceCents);
    }
}
