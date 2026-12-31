package dojo.mvvm;

public class AccountTakenException extends RuntimeException {
    public AccountTakenException(String email) {
        super("email already registered: " + email);
    }
}
