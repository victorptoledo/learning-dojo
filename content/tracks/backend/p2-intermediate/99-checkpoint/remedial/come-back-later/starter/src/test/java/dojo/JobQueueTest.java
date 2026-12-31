package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Clock;
import java.time.Duration;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class JobQueueTest {
    @Test
    void a_job_that_is_done_is_gone() {
        var queue = new JobQueue(Duration.ofSeconds(30), 3, Clock.systemUTC());
        queue.send("resize cat.jpg");
        Job job = queue.receive().orElseThrow();
        assertEquals("resize cat.jpg", job.body());
        assertEquals(Optional.empty(), queue.receive());
        assertTrue(queue.done(job.receipt()));
    }
}
