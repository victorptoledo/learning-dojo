/** A failure worth retrying: a timeout, a dropped connection, a 503. */
export class TransientError extends Error {
  override name = "TransientError";
}

/** The circuit is open: the call was not even attempted. */
export class CircuitOpenError extends Error {
  override name = "CircuitOpenError";

  constructor() {
    super("circuit open");
  }
}
