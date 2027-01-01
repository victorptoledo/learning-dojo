package dojo;

import java.util.List;

public interface Pricing {
    /** The amount to charge, in cents. See README.md for the rules. */
    long total(List<Line> lines, String coupon, Tier tier);
}
