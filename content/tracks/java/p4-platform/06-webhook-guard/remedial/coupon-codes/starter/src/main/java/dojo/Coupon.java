package dojo;

import java.util.Optional;

/** The parts of a coupon code. */
public record Coupon(String name, int percent, String signature) {
    /** Reads a code such as SPRING-20-7f3a9c01, without checking the signature. */
    public static Optional<Coupon> parse(String code) {
        throw new UnsupportedOperationException("todo parse " + code);
    }
}
