import assert from "node:assert/strict";
import { test } from "node:test";
import { Observable } from "../mvvm/observable.ts";
import { type AccountService, AccountTakenError, SignUpViewModel } from "../mvvm/signUp.ts";

test("an observable emits now, then only on change, until unsubscribed", () => {
  const name = new Observable<string | undefined>("a");
  const seen: (string | undefined)[] = [];
  const stop = name.subscribe((value) => seen.push(value));
  for (const value of ["b", "b", undefined, undefined]) name.value = value;
  stop();
  name.value = "c";
  assert.deepEqual(seen, ["a", "b", undefined]);
  assert.equal(name.value, "c");
});

test("a listener may unsubscribe while being notified", () => {
  const number = new Observable(0);
  const seen: number[] = [];
  const other: number[] = [];
  const stop = number.subscribe((value) => {
    seen.push(value);
    if (value === 1) stop();
  });
  number.subscribe((value) => other.push(value));
  number.value = 1;
  number.value = 2;
  assert.deepEqual(seen, [0, 1]);
  assert.deepEqual(other, [0, 1, 2]);
});

/** Accounts that remember what they created. */
function fakeAccounts() {
  const created: string[] = [];
  const service: AccountService = {
    async create(email, password) {
      created.push(`${email}/${password}`);
    },
  };
  return { created, service };
}

test("errors appear only for invalid, non-empty input", () => {
  const form = new SignUpViewModel(fakeAccounts().service);
  assert.equal(form.emailError.value, undefined);
  for (const bad of ["ana", "ana@", "@x.com", "ana@x", "a@b@c.com", "ana@x.", "a na@x.com", "ana@.com"]) {
    form.email.value = bad;
    assert.equal(form.emailError.value, "Enter a valid email", bad);
  }
  for (const fine of ["ana@example.com", ""]) {
    form.email.value = fine;
    assert.equal(form.emailError.value, undefined);
  }
  form.password.value = "short";
  assert.equal(form.passwordError.value, "At least 8 characters");
  form.password.value = "long enough";
  assert.equal(form.passwordError.value, undefined);
});

test("canSubmit follows the inputs, and a bound view sees every change", async () => {
  const { created, service } = fakeAccounts();
  const form = new SignUpViewModel(service);
  const button: boolean[] = [];
  form.canSubmit.subscribe((enabled) => button.push(enabled));
  form.email.value = "ana@example.com";
  form.password.value = "secret-pass";
  form.password.value = "secret-pass2";
  form.email.value = "nope";
  assert.deepEqual(button, [false, true, false]);
  assert.equal(await form.submit(), false);
  assert.deepEqual(created, []);
});

test("submit disables the button while the request is pending and reports success", async () => {
  const { created, service } = fakeAccounts();
  const answer = Promise.withResolvers<void>();
  const form = new SignUpViewModel({
    create: async (email, password) => {
      await answer.promise;
      await service.create(email, password);
    },
  });
  const statuses: string[] = [];
  form.status.subscribe((status) => statuses.push(status));
  form.email.value = "  ana@example.com ";
  form.password.value = "secret-pass";
  const submitting = form.submit();
  assert.equal(form.canSubmit.value, false);
  assert.equal(await form.submit(), false, "a second submit while the first is pending");
  answer.resolve();
  assert.equal(await submitting, true);
  assert.deepEqual(created, ["ana@example.com/secret-pass"]);
  assert.deepEqual(statuses, ["", "Creating account...", "Account created"]);
  assert.equal(form.password.value, "");
  assert.equal(form.canSubmit.value, false);
});

test("a taken email is reported and the form can be submitted again", async () => {
  const form = new SignUpViewModel({ create: async (email) => Promise.reject(new AccountTakenError(email)) });
  form.email.value = "ana@example.com";
  form.password.value = "secret-pass";
  assert.equal(await form.submit(), false);
  assert.equal(form.status.value, "Email already registered");
  assert.equal(form.password.value, "secret-pass");
  assert.equal(form.canSubmit.value, true);
});
