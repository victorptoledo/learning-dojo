package dojo.webhooks;

import java.util.HashMap;
import java.util.Map;
import java.util.function.Supplier;

/** The asynchronous request-reply pattern: 202 Accepted, a status resource, then a redirect to the result. */
public final class Jobs {

    public static final String RETRY_AFTER = "5";

    private enum State { PENDING, RUNNING, SUCCEEDED, FAILED }

    private static final class Job {
        final String id;
        final String payload;
        State state = State.PENDING;
        String result;
        String error;

        Job(String id, String payload) {
            this.id = id;
            this.payload = payload;
        }
    }

    private final Supplier<String> ids;
    private final Map<String, Job> jobs = new HashMap<>();
    private final Map<String, Job> byKey = new HashMap<>();

    public Jobs(Supplier<String> ids) {
        this.ids = ids;
    }

    public Response submit(String idempotencyKey, String payload) {
        if (idempotencyKey != null && byKey.containsKey(idempotencyKey)) {
            Job earlier = byKey.get(idempotencyKey);
            if (!earlier.payload.equals(payload)) {
                return problem(422, "Unprocessable Content", "Idempotency-Key reused with a different request");
            }
            return accepted(earlier);
        }
        Job job = new Job(ids.get(), payload);
        jobs.put(job.id, job);
        if (idempotencyKey != null) {
            byKey.put(idempotencyKey, job);
        }
        return accepted(job);
    }

    public void start(String id) {
        move(id, State.PENDING, State.RUNNING);
    }

    public void complete(String id, String resultUrl) {
        move(id, State.RUNNING, State.SUCCEEDED).result = resultUrl;
    }

    public void fail(String id, String reason) {
        move(id, State.RUNNING, State.FAILED).error = reason;
    }

    public Response status(String id) {
        Job job = jobs.get(id);
        if (job == null) {
            return problem(404, "Not Found", "No job " + id);
        }
        return switch (job.state) {
            case PENDING, RUNNING -> new Response(200,
                    Map.of("Content-Type", "application/json", "Retry-After", RETRY_AFTER), body(job, null));
            case SUCCEEDED -> new Response(303, Map.of("Location", job.result), "");
            case FAILED -> new Response(200, Map.of("Content-Type", "application/json"), body(job, job.error));
        };
    }

    private Job move(String id, State from, State to) {
        Job job = jobs.get(id);
        if (job == null || job.state != from) {
            throw new IllegalStateException("job " + id + " is not " + from.name().toLowerCase());
        }
        job.state = to;
        return job;
    }

    private static Response accepted(Job job) {
        return new Response(202, Map.of(
                "Content-Type", "application/json",
                "Location", "/jobs/" + job.id,
                "Retry-After", RETRY_AFTER), body(job, null));
    }

    private static String body(Job job, String error) {
        String status = job.state.name().toLowerCase();
        String base = "{\"id\":\"" + job.id + "\",\"status\":\"" + status + "\"";
        return error == null ? base + "}" : base + ",\"error\":\"" + error + "\"}";
    }

    private static Response problem(int status, String title, String detail) {
        return new Response(status, Map.of("Content-Type", "application/problem+json"),
                "{\"type\":\"about:blank\",\"title\":\"" + title + "\",\"status\":" + status
                        + ",\"detail\":\"" + detail + "\"}");
    }
}
