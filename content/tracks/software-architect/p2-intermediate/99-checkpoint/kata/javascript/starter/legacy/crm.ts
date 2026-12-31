export type CrmRecord = Readonly<Record<string, string>>;

/** The legacy CRM's client library. Do not change it. */
export class CrmClient {
  readonly #records = new Map<string, CrmRecord>();

  /** Adds a record, as the CRM's nightly import would. */
  load(custNo: string, record: CrmRecord): void {
    this.#records.set(custNo, { ...record });
  }

  /** The raw record, or undefined when the customer number is unknown. */
  fetchCustomer(custNo: string): CrmRecord | undefined {
    return this.#records.get(custNo);
  }
}
