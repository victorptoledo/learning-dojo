package dojo;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.Clock;
import java.time.LocalDateTime;

/** The old version: a rule, a console, a file and a clock in one method. */
public class Doorbell {
    public Doorbell(Chime chime, Diary diary, Clock clock) {
        // todo: use them
    }

    public void press() {
        LocalDateTime now = LocalDateTime.now();
        boolean quiet = now.getHour() < 7 || now.getHour() >= 21;
        if (!quiet) {
            System.out.println("DING DONG");
        }
        try {
            Path diary = Path.of(System.getProperty("java.io.tmpdir"), "diary.txt");
            Files.writeString(diary, now + (quiet ? " quiet hours\n" : " rang\n"), StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException e) {
            System.err.println("the diary is broken");
        }
    }
}
