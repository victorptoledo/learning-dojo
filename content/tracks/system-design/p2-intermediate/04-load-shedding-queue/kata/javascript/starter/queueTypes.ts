/** Critical work (checkout, login) is kept; sheddable work (prefetch, batch) goes first. */
export type Priority = "critical" | "sheddable";

/** Counters since the queue was created. */
export interface QueueStats {
  readonly accepted: number;
  readonly rejected: number;
  readonly shed: number;
  readonly expired: number;
  readonly served: number;
}
