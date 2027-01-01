/** One partition changing owner. */
export interface Move {
  readonly partition: number;
  readonly from: string;
  readonly to: string;
}
