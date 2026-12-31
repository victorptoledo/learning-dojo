package dojo;

import java.util.Objects;

/** A name and two parts. */
public final class Robot {
    private final String name;
    private final Motion motion;
    private final Voice voice;

    public Robot(String name, Motion motion, Voice voice) {
        this.name = name;
        this.motion = Objects.requireNonNull(motion, "motion");
        this.voice = Objects.requireNonNull(voice, "voice");
    }

    public String perform(int meters, String words) {
        return name + " " + motion.go(meters) + ": " + voice.say(words);
    }

    public Robot with(Motion motion) {
        return new Robot(name, motion, voice);
    }

    public Robot with(Voice voice) {
        return new Robot(name, motion, voice);
    }
}
