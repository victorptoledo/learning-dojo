/** A bank account. Balances are in cents. */
export interface Account {
  readonly id: string;
  readonly owner: string;
  readonly balanceCents: number;
  readonly frozen: boolean;
}

/** What a client sends to withdraw money. */
export interface WithdrawalRequest {
  readonly amountCents: number;
  readonly reference: string;
}

/** A withdrawal that went through. */
export interface Withdrawal extends WithdrawalRequest {
  readonly id: number;
  readonly accountId: string;
  readonly balanceAfterCents: number;
}

export interface FieldError {
  /** A JSON pointer to the field, such as `#/amountCents`. */
  readonly pointer: string;
  readonly detail: string;
}

/** A request with fields that are missing or wrong. */
export class InvalidRequest extends Error {
  readonly errors: readonly FieldError[];

  constructor(errors: readonly FieldError[]) {
    super("invalid request");
    this.errors = errors;
  }
}

export class AccountNotFound extends Error {
  constructor(id: string) {
    super(`account ${id} does not exist`);
  }
}

export class AccountFrozen extends Error {
  constructor(id: string) {
    super(`account ${id} is frozen`);
  }
}

export class InsufficientFunds extends Error {
  readonly balanceCents: number;
  readonly requestedCents: number;

  constructor(balanceCents: number, requestedCents: number) {
    super(`balance ${balanceCents} is less than the ${requestedCents} requested`);
    this.balanceCents = balanceCents;
    this.requestedCents = requestedCents;
  }
}

/** Checks the JSON of a request: throws an `InvalidRequest` with every field that is wrong. */
export function parseWithdrawal(value: unknown): WithdrawalRequest {
  const { reference, amountCents } = (value ?? {}) as Partial<Record<keyof WithdrawalRequest, unknown>>;
  const errors: FieldError[] = [];
  if (typeof reference !== "string" || reference.trim() === "" || reference.length > 140) {
    errors.push({ pointer: "#/reference", detail: "must be a text of 1 to 140 characters" });
  }
  if (!Number.isSafeInteger(amountCents) || (amountCents as number) <= 0) {
    errors.push({ pointer: "#/amountCents", detail: "must be a whole number above 0" });
  }
  if (errors.length > 0) throw new InvalidRequest(errors);
  return { reference, amountCents } as WithdrawalRequest;
}

/**
 * The bank, in memory. Written for you. Seeded with acc-1 (Ada, 100.00), acc-2 (Linus, 5.00) and
 * acc-3 (Grace, 20.00, frozen).
 */
export class Bank {
  readonly #accounts = new Map<string, Account>([
    ["acc-1", { id: "acc-1", owner: "Ada", balanceCents: 10_000, frozen: false }],
    ["acc-2", { id: "acc-2", owner: "Linus", balanceCents: 500, frozen: false }],
    ["acc-3", { id: "acc-3", owner: "Grace", balanceCents: 2_000, frozen: true }],
  ]);
  #nextWithdrawal = 1;

  account(id: string): Account {
    const account = this.#accounts.get(id);
    if (!account) throw new AccountNotFound(id);
    return account;
  }

  withdraw(accountId: string, { amountCents, reference }: WithdrawalRequest): Withdrawal {
    const account = this.account(accountId);
    if (amountCents === 666) {
      // A bug deep in a dependency: its message is not for clients.
      throw new TypeError("LedgerClient failed at 10.0.3.7:5432 (user=ledger_rw)");
    }
    if (account.frozen) throw new AccountFrozen(accountId);
    if (account.balanceCents < amountCents) throw new InsufficientFunds(account.balanceCents, amountCents);
    const balanceAfterCents = account.balanceCents - amountCents;
    this.#accounts.set(accountId, { ...account, balanceCents: balanceAfterCents });
    return { id: this.#nextWithdrawal++, accountId, amountCents, reference, balanceAfterCents };
  }
}
