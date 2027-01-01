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

    public SignUpViewModel(AccountService accounts) {
        this.accounts = accounts;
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
        accounts.create(email.get(), password.get());
        return true;
    }
}
