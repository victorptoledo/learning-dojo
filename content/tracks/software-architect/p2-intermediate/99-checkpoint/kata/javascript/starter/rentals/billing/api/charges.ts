/** Do not change it. */
export interface ChargeRequest {
  readonly customerId: string;
  readonly reference: string;
  readonly amountCents: number;
}

/** Do not change it. */
export interface ChargeReceipt {
  readonly chargeId: string;
  readonly customerId: string;
  readonly reference: string;
  readonly amountCents: number;
}
