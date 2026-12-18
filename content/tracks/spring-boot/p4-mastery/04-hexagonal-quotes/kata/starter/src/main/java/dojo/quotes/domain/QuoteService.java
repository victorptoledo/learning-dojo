package dojo.quotes.domain;

import java.util.List;
import java.util.OptionalLong;
import org.springframework.stereotype.Service;

@Service
public class QuoteService {
    private final List<CarrierRates> carriers;

    public QuoteService(List<CarrierRates> carriers) {
        this.carriers = carriers;
    }

    public Quote cheapest(Parcel parcel) {
        for (CarrierRates carrier : carriers) {
            OptionalLong price = carrier.priceCents(parcel);
            if (price.isPresent()) {
                return new Quote(carrier.name(), price.getAsLong());
            }
        }
        throw new NoCarrierAvailable(parcel);
    }

    public int carrierCount() {
        return carriers.size();
    }
}
