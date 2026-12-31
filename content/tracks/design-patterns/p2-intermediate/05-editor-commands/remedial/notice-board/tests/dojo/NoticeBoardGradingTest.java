package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

class NoticeBoardGradingTest {
    final NoticeBoard board = new NoticeBoard();
    final List<String> heard = new ArrayList<>();

    Consumer<String> member(String name) {
        return notice -> heard.add(name + ":" + notice);
    }

    @Test
    void in_the_order_of_the_subscriptions() {
        board.subscribe("t", member("a"));
        board.subscribe("t", member("b"));
        board.subscribe("u", member("c"));
        assertEquals(2, board.publish("t", "1"));
        assertEquals(1, board.publish("u", "2"));
        assertEquals(List.of("a:1", "b:1", "c:2"), heard);
    }

    @Test
    void a_member_that_throws_does_not_stop_the_others() {
        board.subscribe("t", member("a"));
        board.subscribe("t", notice -> {
            throw new IllegalStateException("bad " + notice);
        });
        board.subscribe("t", member("b"));
        assertEquals(2, board.publish("t", "1"));
        assertEquals(2, board.publish("t", "2"));
        assertEquals(List.of("a:1", "b:1", "a:2", "b:2"), heard);
        assertEquals(List.of("bad 1", "bad 2"), board.problems().stream().map(Throwable::getMessage).toList());
    }

    @Test
    void canceling_ends_one_subscription_and_twice_does_no_harm() {
        Consumer<String> same = member("a");
        Subscription first = board.subscribe("t", same);
        Subscription second = board.subscribe("t", same);
        assertEquals(2, board.publish("t", "1"));
        first.cancel();
        first.cancel();
        assertEquals(1, board.publish("t", "2"));
        second.cancel();
        assertEquals(0, board.publish("t", "3"));
        assertEquals(List.of("a:1", "a:1", "a:2"), heard);
    }

    @Test
    void members_can_come_and_go_during_a_notice() {
        Subscription[] later = new Subscription[1];
        Subscription[] once = new Subscription[1];
        once[0] = board.subscribe("t", notice -> {
            heard.add("once:" + notice);
            once[0].cancel();
            later[0].cancel();
            board.subscribe("t", member("new"));
        });
        later[0] = board.subscribe("t", member("later"));
        assertEquals(2, board.publish("t", "1"));
        assertEquals(List.of(), board.problems());
        assertEquals(1, board.publish("t", "2"));
        assertEquals(List.of("once:1", "later:1", "new:2"), heard);
    }

    @Test
    void the_list_of_problems_belongs_to_the_board() {
        board.subscribe("t", notice -> {
            throw new IllegalStateException("x");
        });
        List<Exception> before = board.problems();
        board.publish("t", "1");
        assertEquals(0, before.size());
        assertEquals(1, board.problems().size());
        assertThrows(RuntimeException.class, () -> board.problems().clear());
    }
}
