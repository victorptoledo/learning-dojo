package dojo.sessions;

/** The user directory. Checking a password is slow on purpose (a real one hashes it), so call it only when needed. */
public interface Users {

    /** True when the user exists and the password is theirs; false for an unknown user or a wrong password. */
    boolean check(String username, String password);
}
