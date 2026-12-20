package dojo.quotes.domain;

/** The price one carrier asks for one parcel. */
public record Quote(String carrier, long priceCents) {
}
