// A small helper for the kata, the role BigDecimal plays in Java. Leave it as it is. A real
// bank would use a decimal library; these amounts stay well inside a number's precision.

/** `value` rounded to `decimals` places, halves to the even neighbour (banker's rounding). */
export function roundHalfEven(value: number, decimals = 0): number {
  const factor = 10 ** decimals;
  const scaled = value * factor;
  const floor = Math.floor(scaled);
  const fraction = scaled - floor;
  const nearHalf = Math.abs(fraction - 0.5) < 1e-9;
  const rounded = nearHalf ? (floor % 2 === 0 ? floor : floor + 1) : Math.round(scaled);
  return rounded / factor;
}
