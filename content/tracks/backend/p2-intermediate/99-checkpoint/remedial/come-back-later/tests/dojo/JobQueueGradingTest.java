package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import org.junit.jupiter.api.Test;

class JobQueueGradingTest {
    static class MovingClock extends Clock {
        volatile Instant now = Instant.parse("2030-01-01T00:00:00Z");

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }

    final MovingClock clock = new MovingClock();
    final JobQueue queue = new JobQueue(Duration.ofSeconds(30), 3, clock);

    void pass(int seconds) {
        clock.now = clock.now.plusSeconds(seconds);
    }

    Job take(String expected) {
        Job job = queue.receive().orElse(new Job("nothing", 0, ""));
        assertEquals(expected, job.body() + " " + job.attempt());
        return job;
    }

    @Test
    void a_silent_worker_loses_the_job() {
        queue.send("a");
        queue.send("b");
        Job first = take("a 1");
        pass(29);
        take("b 1");
        take("nothing 0");
        pass(1);
        Job second = take("a 2");
        assertNotEquals(first.receipt(), second.receipt());
        assertFalse(queue.done(first.receipt()), "the old worker is too late");
        assertTrue(queue.done(second.receipt()));
        assertFalse(queue.done(second.receipt()));
    }

    @Test
    void too_late_even_when_nobody_took_it() {
        queue.send("a");
        Job job = take("a 1");
        pass(30);
        assertFalse(queue.done(job.receipt()));
        assertFalse(queue.extend(job.receipt(), Duration.ofSeconds(30)));
        assertFalse(queue.giveUp(job.receipt()));
        take("a 2");
    }

    @Test
    void still_working() {
        queue.send("a");
        Job job = take("a 1");
        pass(20);
        assertTrue(queue.extend(job.receipt(), Duration.ofSeconds(60)));
        pass(59);
        take("nothing 0");
        assertTrue(queue.done(job.receipt()));
        pass(100);
        take("nothing 0");
    }

    @Test
    void giving_up_is_faster_than_waiting() {
        queue.send("a");
        queue.send("b");
        Job job = take("a 1");
        assertTrue(queue.giveUp(job.receipt()));
        assertFalse(queue.giveUp(job.receipt()));
        take("a 2");
        take("b 1");
    }

    @Test
    void a_bad_job_goes_away_after_three_tries() {
        queue.send("bad");
        queue.send("good");
        queue.giveUp(take("bad 1").receipt());
        queue.giveUp(take("bad 2").receipt());
        take("bad 3");
        assertEquals(List.of(), queue.dead());
        pass(29);
        assertEquals(List.of(), queue.dead());
        pass(1);
        assertEquals(List.of("bad"), queue.dead());
        take("good 1");
        take("nothing 0");
    }

    @Test
    void the_last_try_can_still_succeed() {
        queue.send("a");
        pass(0);
        for (int i = 1; i < 3; i++) {
            take("a " + i);
            pass(30);
        }
        assertTrue(queue.done(take("a 3").receipt()));
        pass(30);
        assertEquals(List.of(), queue.dead());
    }

    @Test
    void many_workers_never_share_a_job() {
        for (int i = 0; i < 4_000; i++) {
            queue.send("job" + i);
        }
        Set<String> seen = ConcurrentHashMap.newKeySet();
        try (var workers = Executors.newFixedThreadPool(8)) {
            for (int w = 0; w < 8; w++) {
                workers.submit(() -> {
                    for (var job = queue.receive(); job.isPresent(); job = queue.receive()) {
                        seen.add(job.get().body() + job.get().attempt());
                        queue.done(job.get().receipt());
                    }
                });
            }
        }
        assertEquals(4_000, seen.size());
        assertTrue(seen.stream().allMatch(text -> text.endsWith("1")));
    }
}
