package dojo.mvvm;

/** The view model of a sign-up form: no UI types, only observables and commands. See README.md. */
public final class SignUpViewModel {
    private final AccountService accounts;
    private final Observable<String> email = new Observable<>("");
    private final Observable<String> password = new Observable<>("");
    private final Observable<String> emailError = new Observable<>(null);
    private final Observable<String> passwordError = new Observable<>(null);
    private final Observable<Boolean> canSubmit = new Observable<>(false);
    private final Observable<String> status = new Observable<>("");
    private boolean busy;

    public SignUpViewModel(AccountService accounts) {
        this.accounts = accounts;
        email.subscribe(value -> update());
        password.subscribe(value -> update());
    }

    private static boolean validEmail(String value) {
        int at = value.indexOf('@');
        return at > 0 && at == value.lastIndexOf('@') && value.indexOf('.', at + 2) > at + 1
                && !value.endsWith(".") && value.chars().noneMatch(Character::isWhitespace);
    }

    private void update() {
        String e = email.get() == null ? "" : email.get().strip();
        String p = password.get() == null ? "" : password.get();
        emailError.set(e.isEmpty() || validEmail(e) ? null : "Enter a valid email");
        passwordError.set(p.isEmpty() || p.length() >= 8 ? null : "At least 8 characters");
        canSubmit.set(!busy && validEmail(e) && p.length() >= 8);
    }

    public Observable<String> email() {
        return email;
    }

    public Observable<String> password() {
        return password;
    }

    public Observable<String> emailError() {
        return emailError;
    }

    public Observable<String> passwordError() {
        return passwordError;
    }

    public Observable<Boolean> canSubmit() {
        return canSubmit;
    }

    public Observable<String> status() {
        return status;
    }

    public boolean submit() {
        if (!canSubmit.get()) {
            return false;
        }
        busy = true;
        update();
        status.set("Creating account...");
        try {
            accounts.create(email.get().strip(), password.get());
            status.set("Account created");
            password.set("");
            return true;
        } catch (AccountTakenException e) {
            status.set("Email already registered");
            return false;
        } finally {
            busy = false;
            update();
        }
    }
}
