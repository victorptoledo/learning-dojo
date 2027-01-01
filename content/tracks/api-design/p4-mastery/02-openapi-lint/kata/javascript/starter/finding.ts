/** One violation of the style guide. */
export interface Finding {
  /** The rule id, for example "operation-id". */
  readonly rule: string;
  /** Where it is, as an RFC 6901 JSON Pointer, for example "/paths/~1orders/get". */
  readonly pointer: string;
  /** What is wrong, for a human. */
  readonly message: string;
}
