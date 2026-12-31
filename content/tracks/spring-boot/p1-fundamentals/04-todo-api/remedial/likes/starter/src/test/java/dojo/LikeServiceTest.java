package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class LikeServiceTest {
    @Test
    void a_second_like_changes_nothing() {
        LikeService service = new LikeService();
        assertTrue(service.add("home", "ada"));
        assertFalse(service.add("home", "ada"));
        assertEquals(new Likes("home", 1, List.of("ada")), service.of("home"));
    }
}
