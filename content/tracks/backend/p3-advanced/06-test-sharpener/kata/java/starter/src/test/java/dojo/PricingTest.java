package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

/** Your tests. Get the implementation from PricingFactory.create() in every test. */
class PricingTest {
    @Test
    void a_small_order_pays_shipping() {
        Pricing pricing = PricingFactory.create();
        assertEquals(1_499, pricing.total(List.of(new Line("mug", 1_000, 1)), null, Tier.STANDARD));
    }
}
