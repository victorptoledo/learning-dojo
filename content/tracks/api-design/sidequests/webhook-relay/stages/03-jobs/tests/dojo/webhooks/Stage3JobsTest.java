package dojo.webhooks;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class Stage3JobsTest {

    private final AtomicInteger next = new AtomicInteger();
    private final Jobs jobs = new Jobs(() -> "job_" + next.incrementAndGet());

    @Test
    void submitAnswers202WithWhereToLook() {
        Response r = jobs.submit(null, "{\"report\":\"sales\"}");
        assertEquals(202, r.status());
        assertEquals(Map.of("Content-Type", "application/json", "Location", "/jobs/job_1", "Retry-After", "5"), r.headers());
        assertEquals("{\"id\":\"job_1\",\"status\":\"pending\"}", r.body());
    }

    @Test
    void theStatusResourceFollowsTheJob() {
        jobs.submit(null, "{}");
        Response pending = jobs.status("job_1");
        assertEquals(200, pending.status());
        assertEquals("5", pending.headers().get("Retry-After"));
        jobs.start("job_1");
        assertEquals("{\"id\":\"job_1\",\"status\":\"running\"}", jobs.status("job_1").body());
        jobs.complete("job_1", "/reports/r_77");
        Response done = jobs.status("job_1");
        assertEquals(303, done.status());
        assertEquals(Map.of("Location", "/reports/r_77"), done.headers());
    }

    @Test
    void aFailedJobSaysWhy() {
        jobs.submit(null, "{}");
        jobs.start("job_1");
        jobs.fail("job_1", "warehouse timeout");
        Response r = jobs.status("job_1");
        assertEquals(200, r.status());
        assertEquals(Map.of("Content-Type", "application/json"), r.headers());
        assertEquals("{\"id\":\"job_1\",\"status\":\"failed\",\"error\":\"warehouse timeout\"}", r.body());
    }

    @Test
    void anUnknownJobIsAProblem() {
        Response r = jobs.status("job_9");
        assertEquals(404, r.status());
        assertEquals("application/problem+json", r.headers().get("Content-Type"));
        assertEquals("{\"type\":\"about:blank\",\"title\":\"Not Found\",\"status\":404,\"detail\":\"No job job_9\"}", r.body());
    }

    @Test
    void anIdempotencyKeyReturnsTheSameJob() {
        Response first = jobs.submit("k-1", "{\"report\":\"sales\"}");
        Response again = jobs.submit("k-1", "{\"report\":\"sales\"}");
        assertEquals(first.headers().get("Location"), again.headers().get("Location"));
        assertEquals(1, next.get());
        jobs.submit("k-2", "{\"report\":\"sales\"}");
        assertEquals(2, next.get());
    }

    @Test
    void reusingAKeyForAnotherRequestIsRefused() {
        jobs.submit("k-1", "{\"report\":\"sales\"}");
        Response r = jobs.submit("k-1", "{\"report\":\"stock\"}");
        assertEquals(422, r.status());
        assertEquals("{\"type\":\"about:blank\",\"title\":\"Unprocessable Content\",\"status\":422,"
                + "\"detail\":\"Idempotency-Key reused with a different request\"}", r.body());
    }

    @Test
    void transitionsHappenInOrder() {
        jobs.submit(null, "{}");
        assertThrows(IllegalStateException.class, () -> jobs.complete("job_1", "/r"));
        jobs.start("job_1");
        assertThrows(IllegalStateException.class, () -> jobs.start("job_1"));
        assertThrows(IllegalStateException.class, () -> jobs.fail("job_2", "x"));
    }
}
