package dojo.quotes.domain;

import java.util.OptionalLong;

/** A port: what the domain needs from a carrier, whoever implements it. */
public interface CarrierRates {
    String name();

    /** The price for this parcel, or empty when the carrier does not take it. */
    OptionalLong priceCents(Parcel parcel);
}
