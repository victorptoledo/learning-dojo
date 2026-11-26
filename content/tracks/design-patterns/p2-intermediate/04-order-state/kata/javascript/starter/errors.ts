/** An order cannot take that step from the state it is in. */
export class IllegalTransitionError extends Error {
  override name = "IllegalTransitionError";
}
