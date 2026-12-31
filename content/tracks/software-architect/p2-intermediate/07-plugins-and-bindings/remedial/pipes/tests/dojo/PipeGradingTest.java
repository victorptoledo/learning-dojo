package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class PipeGradingTest {
    static final Pipe<Integer, Integer> START = Pipe.start();

    @Test
    void each_step_alone() {
        var numbers = List.of(1, 2, 3, 4, 5);
        assertEquals(numbers, START.run(numbers));
        assertEquals(List.of("1!", "2!"), START.map(n -> n + "!").run(List.of(1, 2)));
        assertEquals(List.of(2, 4), START.filter(n -> n % 2 == 0).run(numbers));
        assertEquals(List.of(1, 1, 3, 3), START.split(n -> n == 2 ? List.<Integer>of() : List.of(n, n)).run(List.of(1, 2, 3)));
        assertEquals(List.of(List.of(1, 2), List.of(3, 4), List.of(5)), START.batch(2).run(numbers));
    }

    @Test
    void a_batch_without_a_rest() {
        assertEquals(List.of(List.of(1, 2)), START.batch(2).run(List.of(1, 2)));
        assertEquals(List.of(), START.batch(2).run(List.of()));
        assertThrows(IllegalArgumentException.class, () -> START.batch(0));
    }

    @Test
    void the_rest_goes_through_the_next_steps_too() {
        var pipe = START.batch(2).map(List::size).batch(2).map(Object::toString);
        assertEquals(List.of("[2, 2]", "[1]"), pipe.run(List.of(1, 2, 3, 4, 5)));
    }

    @Test
    void two_pipes_together() {
        var twice = START.map(n -> n * 2);
        var pairs = Pipe.<Integer>start().batch(2);
        assertEquals(List.of(List.of(2, 4), List.of(6)), twice.then(pairs).run(List.of(1, 2, 3)));
        assertEquals(List.of(4, 8), twice.then(twice).run(List.of(1, 2)));
        assertEquals(List.of(List.of(List.of(1, 2), List.of(3))), pairs.then(Pipe.<List<Integer>>start().batch(5)).run(List.of(1, 2, 3)));
    }

    @Test
    void a_pipe_never_changes() {
        var pipe = START.batch(2);
        pipe.map(List::size);
        assertEquals(List.of(List.of(1)), pipe.run(List.of(1)));
        assertEquals(List.of(List.of(2)), pipe.run(List.of(2)), "something is left from the first run");
        assertEquals(List.of(3), START.run(List.of(3)));
    }

    @Test
    void one_value_after_the_other() {
        List<String> log = new ArrayList<>();
        START.map(n -> {
            log.add("a" + n);
            return n;
        }).filter(n -> n != 2).map(n -> log.add("b" + n)).run(List.of(1, 2, 3));
        assertEquals("[a1, b1, a2, a3, b3]", log.toString());
    }

    @Test
    void a_million_values() {
        Iterator<Integer> numbers = IntStream.range(0, 1_000_000).iterator();
        var sums = START.batch(1_000).map(list -> list.stream().mapToLong(n -> n).sum()).batch(1_000).map(list -> list.stream().mapToLong(n -> n).sum());
        assertEquals(List.of(499_999_500_000L), sums.run(() -> numbers));
    }
}
