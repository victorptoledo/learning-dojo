package dojo.mvvm;

/** The model side: creates accounts. Throws AccountTakenException when the email is in use. */
public interface AccountService {
    void create(String email, String password);
}
