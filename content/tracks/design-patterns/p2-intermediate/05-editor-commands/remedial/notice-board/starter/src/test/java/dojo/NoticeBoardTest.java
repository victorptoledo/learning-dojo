package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class NoticeBoardTest {
    @Test
    void only_members_of_the_topic_hear_it() {
        var board = new NoticeBoard();
        List<String> chess = new ArrayList<>();
        Subscription subscription = board.subscribe("chess", chess::add);
        assertEquals(1, board.publish("chess", "Tuesday at 7"));
        assertEquals(0, board.publish("golf", "Sunday"));
        subscription.cancel();
        assertEquals(0, board.publish("chess", "moved"));
        assertEquals(List.of("Tuesday at 7"), chess);
    }
}
