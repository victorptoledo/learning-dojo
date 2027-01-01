namespace Dojo;

public enum FloatKind { Zero, Subnormal, Normal, Infinity, NaN }

/// <summary>The parts of an IEEE 754 binary32 value; the exponent is null for zero, infinity and NaN.</summary>
public readonly record struct Float32(
    int Sign, int BiasedExponent, int Fraction, FloatKind Kind, int? Exponent, double Value);
