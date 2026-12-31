package dojo;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class VoterTest {
    @Test
    void one_vote_per_term() {
        var voter = new Voter(1, null, 1, 5);
        assertTrue(voter.ask(new Request(2, "a", 1, 5)));
        assertFalse(voter.ask(new Request(2, "b", 1, 5)));
        assertTrue(voter.ask(new Request(3, "b", 1, 5)));
    }
}
