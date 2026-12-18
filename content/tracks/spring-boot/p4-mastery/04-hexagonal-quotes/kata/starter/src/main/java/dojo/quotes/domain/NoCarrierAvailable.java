package dojo.quotes.domain;

public class NoCarrierAvailable extends RuntimeException {
    public NoCarrierAvailable(Parcel parcel) {
        super("no carrier takes a parcel of " + parcel.weightGrams() + " g to " + parcel.zone());
    }
}
