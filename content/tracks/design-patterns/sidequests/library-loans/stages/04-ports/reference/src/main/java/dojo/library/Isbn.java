package dojo.library;

import java.util.Optional;

/** ISBN-10 and ISBN-13, with their check digits. */
public final class Isbn {

    private Isbn() {}

    private static String digits(String isbn) {
        return isbn.replace("-", "").replace(" ", "");
    }

    public static boolean valid13(String isbn) {
        String d = digits(isbn);
        if (!d.matches("\\d{13}")) {
            return false;
        }
        return check13(d.substring(0, 12)) == d.charAt(12) - '0';
    }

    public static boolean valid10(String isbn) {
        String d = digits(isbn);
        if (!d.matches("\\d{9}[\\dX]")) {
            return false;
        }
        return check10(d.substring(0, 9)) == d.charAt(9);
    }

    public static String toIsbn13(String isbn10) {
        if (!valid10(isbn10)) {
            throw new IllegalArgumentException("not an ISBN-10: " + isbn10);
        }
        String body = "978" + digits(isbn10).substring(0, 9);
        return body + check13(body);
    }

    public static Optional<String> toIsbn10(String isbn13) {
        if (!valid13(isbn13)) {
            throw new IllegalArgumentException("not an ISBN-13: " + isbn13);
        }
        String d = digits(isbn13);
        if (!d.startsWith("978")) {
            return Optional.empty();
        }
        String body = d.substring(3, 12);
        return Optional.of(body + check10(body));
    }

    private static int check13(String twelve) {
        int sum = 0;
        for (int i = 0; i < 12; i++) {
            sum += (twelve.charAt(i) - '0') * (i % 2 == 0 ? 1 : 3);
        }
        return (10 - sum % 10) % 10;
    }

    private static char check10(String nine) {
        int sum = 0;
        for (int i = 0; i < 9; i++) {
            sum += (nine.charAt(i) - '0') * (10 - i);
        }
        int check = (11 - sum % 11) % 11;
        return check == 10 ? 'X' : (char) ('0' + check);
    }
}
