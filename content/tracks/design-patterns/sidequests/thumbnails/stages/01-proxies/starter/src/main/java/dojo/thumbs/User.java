package dojo.thumbs;

/** Who is asking: a signed-in user, or an anonymous visitor. */
public record User(String name, boolean signedIn) {

    public static User anonymous() {
        return new User("anonymous", false);
    }
}
