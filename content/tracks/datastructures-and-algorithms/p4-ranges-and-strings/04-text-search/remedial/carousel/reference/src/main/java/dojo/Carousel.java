package dojo;

/** Texts that go around in a circle. */
public class Carousel {
    /** The fewest steps to the left from text to shown, or -1. */
    public static int turned(String text, String shown) {
        int n = text.length();
        if (n != shown.length()) {
            return -1;
        }
        if (n == 0) {
            return 0;
        }
        int[] border = borders(shown);
        int matched = 0;
        for (int i = 0; i < 2 * n - 1; i++) {
            char next = text.charAt(i % n);
            while (matched > 0 && shown.charAt(matched) != next) {
                matched = border[matched - 1];
            }
            if (shown.charAt(matched) == next) {
                matched++;
            }
            if (matched == n) {
                return i - n + 1;
            }
        }
        return -1;
    }

    /** The shortest longer text that starts and ends with the text. */
    public static String shortestSign(String text) {
        if (text.isEmpty()) {
            return "";
        }
        return text + text.substring(borders(text)[text.length() - 1]);
    }

    /** For each position, the length of the longest proper prefix that ends there. */
    private static int[] borders(String text) {
        int[] border = new int[text.length()];
        for (int i = 1; i < border.length; i++) {
            int length = border[i - 1];
            while (length > 0 && text.charAt(length) != text.charAt(i)) {
                length = border[length - 1];
            }
            border[i] = text.charAt(length) == text.charAt(i) ? length + 1 : 0;
        }
        return border;
    }
}
