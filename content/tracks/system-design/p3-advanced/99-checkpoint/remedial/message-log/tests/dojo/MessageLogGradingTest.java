package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class MessageLogGradingTest {
    static List<String> bodies(List<Message> messages) {
        return messages.stream().map(Message::body).toList();
    }

    @Test
    void a_key_has_one_partition() {
        var log = new MessageLog(4);
        assertEquals(new Message(1, 0, "a", "x"), log.append("a", "x"));
        assertEquals(new Message(2, 0, "b", "x"), log.append("b", "x"));
        assertEquals(new Message(1, 1, "a", "y"), log.append("a", "y"));
        assertEquals(0, log.append("polygenelubricants", "z").partition());
    }

    @Test
    void groups_read_for_themselves() {
        var log = new MessageLog(1);
        for (String body : List.of("1", "2", "3")) {
            log.append("a", body);
        }
        assertEquals(List.of("1", "2"), bodies(log.poll("g", 0, 2)));
        assertEquals(List.of("1", "2"), bodies(log.poll("g", 0, 2)), "polling is not finishing");
        log.commit("g", 0, 2);
        assertEquals(List.of("3"), bodies(log.poll("g", 0, 2)));
        assertEquals(List.of("1", "2", "3"), bodies(log.poll("other", 0, 9)));
        assertEquals(1, log.lag("g"));
        assertEquals(3, log.lag("other"));
        log.commit("g", 0, 0);
        assertEquals(3, log.lag("g"));
    }

    @Test
    void offsets_that_do_not_exist() {
        var log = new MessageLog(1);
        log.append("a", "1");
        log.commit("g", 0, 1);
        assertThrows(IllegalArgumentException.class, () -> log.commit("g", 0, 2));
        assertThrows(IllegalArgumentException.class, () -> log.commit("g", 0, -1));
        assertEquals(0, log.lag("g"));
    }

    @Test
    void a_message_that_comes_twice_is_booked_once() {
        var log = new MessageLog(1);
        log.append("a", "10");
        log.append("a", "20");
        var balances = new Balances(log, "g");
        assertEquals(2, balances.run(0));
        log.commit("g", 0, 0); // as after a crash between booking and commit
        log.append("a", "5");
        assertEquals(1, balances.run(0));
        assertEquals(35, balances.of("a"));
        assertEquals(0, log.lag("g"));
        assertEquals(0, balances.run(0));
    }

    @Test
    void a_broken_message_does_not_stop_the_others() {
        var log = new MessageLog(1);
        log.append("a", "10");
        Message bad = log.append("a", "ten");
        log.append("a", "1");
        var balances = new Balances(log, "g");
        assertEquals(2, balances.run(0));
        log.commit("g", 0, 0);
        balances.run(0);
        assertEquals(List.of(bad), balances.broken());
        assertEquals(11, balances.of("a"));
        assertEquals(0, balances.of("nobody"));
    }

    @Test
    void many_messages_in_many_partitions() {
        var log = new MessageLog(3);
        for (int i = 0; i < 95; i++) {
            log.append("k" + i % 7, "1");
        }
        var balances = new Balances(log, "g");
        assertEquals(95, log.lag("g"));
        assertEquals(10, balances.run(0));
        assertEquals(85, log.lag("g"));
        for (int round = 0; round < 10; round++) {
            for (int partition = 0; partition < 3; partition++) {
                balances.run(partition);
            }
        }
        assertEquals(0, log.lag("g"));
        long sum = 0;
        for (int i = 0; i < 7; i++) {
            sum += balances.of("k" + i);
        }
        assertEquals(95, sum);
    }
}
