package dojo;

import java.util.Locale;

/** The parts that the factory has in stock. */
public class Parts {
    public static Motion wheels() {
        return meters -> "rolls " + meters + " m";
    }

    public static Motion wings(int most) {
        return meters -> "flies " + Math.min(meters, most) + " m";
    }

    public static Voice silent() {
        return words -> "...";
    }

    public static Voice loud() {
        return words -> words.toUpperCase(Locale.ROOT) + "!";
    }

    public static Voice twice(Voice voice) {
        return words -> voice.say(words) + " " + voice.say(words);
    }
}
