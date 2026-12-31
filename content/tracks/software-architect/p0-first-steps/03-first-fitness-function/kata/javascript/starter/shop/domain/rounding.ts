/** `amount / divisor` for whole, non-negative numbers, rounded half to even. */
export function divideHalfEven(amount: number, divisor: number): number {
  const quotient = Math.floor(amount / divisor);
  const twice = 2 * (amount % divisor);
  const up = twice > divisor || (twice === divisor && quotient % 2 === 1);
  return up ? quotient + 1 : quotient;
}
