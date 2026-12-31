package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.LocalDateTime;
import java.time.LocalTime;

/** Knows when a bell may ring. */
public class Doorbell {
    private static final LocalTime MORNING = LocalTime.of(7, 0);
    private static final LocalTime EVENING = LocalTime.of(21, 0);
    private static final Duration PATIENCE = Duration.ofMinutes(5);
    private static final int URGENT = 3;

    private final Chime chime;
    private final Diary diary;
    private final Clock clock;

    public Doorbell(Chime chime, Diary diary, Clock clock) {
        this.chime = chime;
        this.diary = diary;
        this.clock = clock;
    }

    public void press() {
        LocalDateTime now = LocalDateTime.now(clock);
        if (isDay(now.toLocalTime())) {
            ring(10, now, "rang");
        } else if (earlierVisits(now) + 1 >= URGENT) {
            ring(3, now, "rang at night");
        } else {
            write(now, "quiet hours");
        }
    }

    private static boolean isDay(LocalTime time) {
        return !time.isBefore(MORNING) && time.isBefore(EVENING);
    }

    private void ring(int volume, LocalDateTime now, String text) {
        chime.ring(volume);
        write(now, text);
    }

    private long earlierVisits(LocalDateTime now) {
        try {
            return diary.visitsSince(now.minus(PATIENCE));
        } catch (RuntimeException e) {
            return 0;
        }
    }

    private void write(LocalDateTime now, String text) {
        try {
            diary.write(now, text);
        } catch (RuntimeException e) {
            // A broken diary must not stop the bell.
        }
    }
}
