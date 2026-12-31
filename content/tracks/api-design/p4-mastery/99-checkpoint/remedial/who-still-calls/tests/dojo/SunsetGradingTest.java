package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Sunset.Plan;
import dojo.Sunset.Step;
import dojo.Sunset.Usage;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import org.junit.jupiter.api.Test;

class SunsetGradingTest {
    static final Instant TODAY = Instant.parse("2030-04-01T00:00:00Z");

    static Call call(String client, String path, int status, int daysAgo) {
        return new Call(client, path, status, TODAY.minus(Duration.ofDays(daysAgo)));
    }

    static void plan(Step step, String clients, Call... calls) {
        assertEquals(new Plan(step, clients.isEmpty() ? List.of() : List.of(clients.split(" "))), Sunset.plan(List.of(calls), 1, TODAY, 30));
    }

    @Test
    void the_most_calls_first() {
        var calls = List.of(call("b", "/v1/x", 200, 3), call("c", "/v1/x", 200, 9), call("c", "/v1", 500, 5), call("a", "/v1/x", 201, 1),
                call("c", "/v1/y", 200, 7));
        assertEquals(List.of(new Usage("c", 3, TODAY.minus(Duration.ofDays(5))), new Usage("a", 1, TODAY.minus(Duration.ofDays(1))),
                new Usage("b", 1, TODAY.minus(Duration.ofDays(3)))), Sunset.usage(calls, 1));
    }

    @Test
    void what_is_version_one() {
        var calls = List.of(call("a", "/v10/x", 200, 1), call("b", "/v1beta/x", 200, 1), call("c", "/api/v1/x", 200, 1),
                call("d", "/v1?page=2", 200, 1), call("e", "/v1/v2", 200, 1), call("f", "/", 200, 1));
        assertEquals(List.of("d", "e"), Sunset.usage(calls, 1).stream().map(Usage::client).toList());
        assertEquals(List.of("a"), Sunset.usage(calls, 10).stream().map(Usage::client).toList());
    }

    @Test
    void who_only_tries_doors_does_not_count() {
        var calls = List.of(call("a", "/v1/x", 401, 1), call("b", "/v1/x", 403, 1), call("c", "/v1/admin", 404, 1), call("d", "/v1/x", 410, 1));
        assertEquals(List.of("d"), Sunset.usage(calls, 1).stream().map(Usage::client).toList());
    }

    @Test
    void nobody_is_there_any_more() {
        plan(Step.SWITCH_OFF, "");
        plan(Step.SWITCH_OFF, "", call("a", "/v1/x", 200, 30), call("a", "/v2/x", 200, 1), call("z", "/v1/x", 404, 1));
        plan(Step.CALL_THEM, "a", call("a", "/v1/x", 200, 29));
    }

    @Test
    void everybody_can_move() {
        plan(Step.BROWN_OUT, "a b", call("b", "/v1/x", 200, 5), call("b", "/v3/x", 200, 4), call("a", "/v1/x", 200, 3), call("a", "/v2/x", 201, 9));
    }

    @Test
    void only_those_who_need_help() {
        plan(Step.CALL_THEM, "c d e", call("e", "/v1/x", 200, 5), call("a", "/v1/x", 200, 5), call("a", "/v2/x", 200, 4),
                call("c", "/v1/x", 200, 3), call("c", "/v2/x", 200, 31), call("d", "/v1/x", 200, 3), call("d", "/v2/x", 404, 3),
                call("e", "/v0/x", 200, 3));
    }
}
