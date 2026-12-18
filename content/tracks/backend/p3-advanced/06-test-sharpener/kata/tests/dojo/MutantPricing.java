package dojo;

import java.util.List;

/** StandardPricing with one bug, named by `bug`. */
final class MutantPricing implements Pricing {
    private final String bug;

    MutantPricing(String bug) {
        this.bug = bug;
    }

    private boolean is(String name) {
        return bug.equals(name);
    }

    @Override
    public long total(List<Line> lines, String coupon, Tier tier) {
        if (lines.isEmpty()) {
            if (is("empty-cart")) {
                return 499;
            }
            throw new IllegalArgumentException("empty cart");
        }
        long subtotal = 0;
        for (Line line : lines) {
            int low = is("quantity-zero") ? 0 : 1;
            int high = is("quantity-101") ? 101 : 100;
            if (line.quantity() < low || line.quantity() > high) {
                throw new IllegalArgumentException("quantity must be between 1 and 100: " + line.sku());
            }
            long lineTotal = line.unitCents() * line.quantity();
            boolean bulk = is("bulk-boundary") ? line.quantity() > 10 : line.quantity() >= 10;
            if (bulk) {
                lineTotal = is("unit-rounding") ? line.unitCents() * 90 / 100 * line.quantity() : lineTotal * 90 / 100;
            }
            subtotal += lineTotal;
        }
        if (is("gold-before-coupon") && tier == Tier.GOLD) {
            subtotal = subtotal * 95 / 100;
        }
        if (coupon != null) {
            if (!coupon.equals("SAVE5")) {
                if (!is("unknown-coupon")) {
                    throw new IllegalArgumentException("unknown coupon: " + coupon);
                }
            } else if (is("coupon-boundary") ? subtotal > 5_000 : subtotal >= 5_000) {
                subtotal -= 500;
            }
        }
        if (!is("gold-before-coupon") && tier == Tier.GOLD) {
            subtotal = is("gold-rounding") ? Math.round(subtotal * 0.95) : subtotal * 95 / 100;
        }
        if (is("shipping-boundary") ? subtotal <= 3_000 : subtotal < 3_000) {
            subtotal += 499;
        }
        return subtotal;
    }
}
