package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Optional;
import java.util.Random;
import java.util.concurrent.Executors;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class TwoChoicesGradingTest {
    final List<Integer> asked = new ArrayList<>();
    final Deque<Integer> answers = new ArrayDeque<>();

    TwoChoices balancer(String... servers) {
        return new TwoChoices(List.of(servers), n -> {
            asked.add(n);
            return answers.remove();
        });
    }

    @Test
    void the_picks_are_two_different_servers() {
        var balancer = balancer("a", "b", "c");
        answers.addAll(List.of(1, 1, 1, 1, 1, 0));
        assertEquals("b", balancer.open().orElseThrow());
        assertEquals("c", balancer.open().orElseThrow(), "b is busy and the second pick is c");
        assertEquals("a", balancer.open().orElseThrow());
        assertEquals(List.of(3, 2, 3, 2, 3, 2), asked);
    }

    @Test
    void the_first_pick_wins_a_tie() {
        var balancer = balancer("a", "b");
        answers.addAll(List.of(1, 0, 0, 0, 0, 0));
        assertEquals("b", balancer.open().orElseThrow());
        assertEquals("a", balancer.open().orElseThrow());
        assertEquals("a", balancer.open().orElseThrow());
    }

    @Test
    void sick_servers_do_not_take_part() {
        var balancer = balancer("a", "b", "c");
        balancer.healthy("a", false);
        answers.addAll(List.of(0, 0));
        assertEquals("b", balancer.open().orElseThrow());
        assertEquals(List.of(2, 1), asked);
        balancer.healthy("b", false);
        assertEquals("c", balancer.open().orElseThrow());
        balancer.healthy("c", false);
        assertEquals(Optional.empty(), balancer.open());
        assertEquals(2, asked.size(), "one server needs no dice");
        assertEquals(1, balancer.openAt("b"));
        balancer.healthy("b", true);
        assertEquals("b", balancer.open().orElseThrow());
        assertEquals(2, balancer.openAt("b"));
    }

    @Test
    void requests_come_to_an_end() {
        var balancer = balancer("a");
        balancer.open();
        balancer.open();
        balancer.close("a");
        assertEquals(1, balancer.openAt("a"));
        balancer.close("a");
        balancer.close("a");
        assertEquals(0, balancer.openAt("a"));
        assertThrows(IllegalArgumentException.class, () -> balancer.close("x"));
        assertThrows(IllegalArgumentException.class, () -> balancer.openAt("x"));
        assertThrows(IllegalArgumentException.class, () -> balancer.healthy("x", true));
    }

    @Test
    void it_is_much_more_even_than_chance() {
        Random random = new Random(1);
        List<String> servers = IntStream.range(0, 50).mapToObj(i -> "s" + i).toList();
        var balancer = new TwoChoices(servers, random::nextInt);
        for (int i = 0; i < 5_000; i++) {
            balancer.open();
        }
        int most = servers.stream().mapToInt(balancer::openAt).max().orElseThrow();
        assertTrue(most <= 105, "a server has " + most + " requests, the mean is 100");
    }

    @Test
    void many_threads_lose_no_request() {
        var balancer = new TwoChoices(List.of("a", "b", "c"), n -> n - 1);
        try (var threads = Executors.newFixedThreadPool(8)) {
            for (int t = 0; t < 8; t++) {
                threads.submit(() -> IntStream.range(0, 10_000).forEach(i -> balancer.open()));
            }
        }
        assertEquals(80_000, balancer.openAt("a") + balancer.openAt("b") + balancer.openAt("c"));
    }
}
