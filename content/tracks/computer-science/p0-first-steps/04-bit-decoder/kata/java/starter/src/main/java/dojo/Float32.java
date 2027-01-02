package dojo;

import java.util.OptionalInt;

/** The parts of an IEEE 754 binary32 value; {@code exponent} is empty for zero, infinity and NaN. */
public record Float32(int sign, int biasedExponent, int fraction, Kind kind, OptionalInt exponent, double value) {
    public enum Kind { ZERO, SUBNORMAL, NORMAL, INFINITY, NAN }
}
