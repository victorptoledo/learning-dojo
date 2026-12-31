package dojo;

/** Greets a visitor. */
public class Welcome {
    public static String text(String name, int hour) {
        String greeting = greeting(Math.floorMod(hour, 24));
        return name == null || name.isBlank() ? greeting + "!" : greeting + ", " + name.strip() + "!";
    }

    private static String greeting(int hour) {
        if (hour >= 5 && hour < 12) {
            return "Good morning";
        }
        return hour >= 12 && hour < 18 ? "Good afternoon" : "Good evening";
    }
}
