package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Duration;
import java.util.List;
import org.junit.jupiter.api.Test;

class FriendsTest {
    @Test
    void one_friend_knows() throws Exception {
        assertEquals(new Answer.Found<>(42), Friends.ask(List.of(() -> 42), Duration.ofSeconds(2)));
    }
}
