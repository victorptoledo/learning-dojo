/** A customer: name, ISO country code, whether the account is active and how many orders it placed. */
export interface Customer {
  readonly name: string;
  readonly country: string;
  readonly active: boolean;
  readonly orders: number;
}
