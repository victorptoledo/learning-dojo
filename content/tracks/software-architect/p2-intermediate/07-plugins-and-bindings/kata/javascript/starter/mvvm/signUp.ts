import { Observable } from "./observable.ts";

/** The email already has an account. */
export class AccountTakenError extends Error {
  constructor(email: string) {
    super(`email already registered: ${email}`);
    this.name = "AccountTakenError";
  }
}

/** The model side: creates accounts. Rejects with AccountTakenError when the email is in use. */
export interface AccountService {
  create(email: string, password: string): Promise<void>;
}

/** The view model of a sign-up form: no DOM, only observables and commands. */
export class SignUpViewModel {
  readonly email = new Observable("");
  readonly password = new Observable("");
  readonly emailError = new Observable<string | undefined>(undefined);
  readonly passwordError = new Observable<string | undefined>(undefined);
  readonly canSubmit = new Observable(false);
  readonly status = new Observable("");
  readonly #accounts: AccountService;

  constructor(accounts: AccountService) {
    this.#accounts = accounts;
    // TODO: recompute emailError, passwordError and canSubmit when an input changes
  }

  async submit(): Promise<boolean> {
    throw new Error(`TODO: create the account with ${typeof this.#accounts.create}`);
  }
}
