package dojo;

/** The adapter: translates the old system into rates. */
public class OldPrices implements Prices {
    public OldPrices(OldPriceSystem system) {
        // todo
    }

    @Override
    public Rate rateOf(String zone) {
        throw new UnsupportedOperationException("todo rateOf");
    }
}
