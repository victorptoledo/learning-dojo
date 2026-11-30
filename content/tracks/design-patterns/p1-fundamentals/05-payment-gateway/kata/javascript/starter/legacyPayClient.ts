/**
 * The payment provider's SDK, version 2 from 2011. You cannot change it: it is a library.
 * Amounts are strings with two decimals ("12.50"), currencies are ISO codes, and the result
 * of a payment is a status code. After an accepted payment, `lastReference()` gives the
 * provider's reference.
 */
export class LegacyPayClient {
  static readonly OK = 0;
  static readonly DECLINED = 1;
  static readonly BUSY = 2;

  private counter = 0;
  private reference = "";

  submit(_account: string, _amount: string, _currencyCode: string): number {
    this.counter++;
    this.reference = `LP-${this.counter}`;
    return LegacyPayClient.OK;
  }

  lastReference(): string {
    return this.reference;
  }
}
