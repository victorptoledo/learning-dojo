/** A rate in whole millionths: 0.9137 is 913_700. Written for you. */
export type RateMillionths = number;

export const ONE: RateMillionths = 1_000_000;

/** A rate, and whether it is an old one because the rates service could not answer. */
export interface RateQuote {
  readonly rate: RateMillionths;
  readonly stale: boolean;
}

/** The cents times the rate. Half a cent goes to the even neighbour. */
export function convert(cents: number, rate: RateMillionths): number {
  const one = BigInt(ONE);
  const product = BigInt(cents) * BigInt(rate);
  const quotient = product / one; // rounded towards zero
  const twice = (product % one) * 2n;
  const distance = twice < 0n ? -twice : twice;
  const away = distance > one || (distance === one && quotient % 2n !== 0n);
  return Number(quotient + (away ? (product < 0n ? -1n : 1n) : 0n));
}
