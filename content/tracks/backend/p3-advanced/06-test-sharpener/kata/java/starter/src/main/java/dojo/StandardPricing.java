package dojo;

import java.util.List;

/** Given and correct: the rules your tests must pin down. Do not change this class. */
public final class StandardPricing implements Pricing {
    @Override
    public long total(List<Line> lines, String coupon, Tier tier) {
        if (lines.isEmpty()) {
            throw new IllegalArgumentException("empty cart");
        }
        long subtotal = 0;
        for (Line line : lines) {
            if (line.quantity() < 1 || line.quantity() > 100) {
                throw new IllegalArgumentException("quantity must be between 1 and 100: " + line.sku());
            }
            long lineTotal = line.unitCents() * line.quantity();
            if (line.quantity() >= 10) {
                lineTotal = lineTotal * 90 / 100;
            }
            subtotal += lineTotal;
        }
        if (coupon != null) {
            if (!coupon.equals("SAVE5")) {
                throw new IllegalArgumentException("unknown coupon: " + coupon);
            }
            if (subtotal >= 5_000) {
                subtotal -= 500;
            }
        }
        if (tier == Tier.GOLD) {
            subtotal = subtotal * 95 / 100;
        }
        if (subtotal < 3_000) {
            subtotal += 499;
        }
        return subtotal;
    }
}
