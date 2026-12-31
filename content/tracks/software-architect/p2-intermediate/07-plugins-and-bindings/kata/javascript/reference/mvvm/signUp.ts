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
  #busy = false;

  constructor(accounts: AccountService) {
    this.#accounts = accounts;
    this.email.subscribe(() => this.#update());
    this.password.subscribe(() => this.#update());
  }

  async submit(): Promise<boolean> {
    if (!this.canSubmit.value) return false;
    this.#busy = true;
    this.#update();
    this.status.value = "Creating account...";
    try {
      await this.#accounts.create(this.email.value.trim(), this.password.value);
      this.status.value = "Account created";
      this.password.value = "";
      return true;
    } catch (error) {
      if (!(error instanceof AccountTakenError)) throw error;
      this.status.value = "Email already registered";
      return false;
    } finally {
      this.#busy = false;
      this.#update();
    }
  }

  #update(): void {
    const email = this.email.value.trim();
    const password = this.password.value;
    const valid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    const longEnough = password.length >= 8;
    this.emailError.value = valid || email === "" ? undefined : "Enter a valid email";
    this.passwordError.value = longEnough || password === "" ? undefined : "At least 8 characters";
    this.canSubmit.value = valid && longEnough && !this.#busy;
  }
}
