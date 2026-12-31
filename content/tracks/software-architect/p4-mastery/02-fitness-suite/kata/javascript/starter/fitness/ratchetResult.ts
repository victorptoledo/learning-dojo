/** What a ratchet run found: the build fails when there are new violations. Do not change it. */
export interface RatchetResult {
  readonly newViolations: string[];
  readonly fixed: string[];
}
