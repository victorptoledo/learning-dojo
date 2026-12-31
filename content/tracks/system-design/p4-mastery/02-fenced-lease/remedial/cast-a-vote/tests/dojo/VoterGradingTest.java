package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Random;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class VoterGradingTest {
    @Test
    void an_old_term_changes_nothing() {
        var voter = new Voter(5, null, 3, 7);
        assertFalse(voter.ask(new Request(4, "a", 9, 99)));
        assertEquals(5, voter.term());
        assertNull(voter.votedFor());
    }

    @Test
    void the_same_candidate_can_ask_again() {
        var voter = new Voter(5, "a", 3, 7);
        assertTrue(voter.ask(new Request(5, "a", 3, 7)));
        assertFalse(voter.ask(new Request(5, "b", 9, 99)));
        assertEquals("a", voter.votedFor());
    }

    @Test
    void a_no_can_also_move_the_term() {
        var voter = new Voter(5, "a", 3, 7);
        assertFalse(voter.ask(new Request(8, "b", 3, 6)));
        assertEquals(8, voter.term());
        assertNull(voter.votedFor(), "nobody has the vote of term 8 yet");
        assertTrue(voter.ask(new Request(8, "c", 3, 7)));
        assertEquals("c", voter.votedFor());
    }

    @Test
    void whose_log_is_up_to_date() {
        assertTrue(new Voter(1, null, 3, 7).ask(new Request(4, "a", 4, 1)), "a later term beats a longer log");
        assertFalse(new Voter(1, null, 3, 7).ask(new Request(4, "a", 2, 99)));
        assertTrue(new Voter(1, null, 3, 7).ask(new Request(4, "a", 3, 8)));
        assertFalse(new Voter(1, null, 3, 7).ask(new Request(4, "a", 3, 6)));
    }

    @Test
    void majorities() {
        assertTrue(Majority.elected(3, 5));
        assertFalse(Majority.elected(2, 5));
        assertFalse(Majority.elected(2, 4), "half is not enough");
        assertTrue(Majority.elected(1, 1));
        assertEquals(7, Majority.committed(List.of(9L, 3L, 7L, 8L, 2L)));
        assertEquals(3, Majority.committed(List.of(9L, 3L, 7L, 2L)), "two of four are no majority");
        assertEquals(4, Majority.committed(List.of(4L)));
        assertEquals(1, Majority.committed(List.of(1L, 5L)));
    }

    @Test
    void never_two_leaders_in_one_term() {
        Random random = new Random(6);
        for (int round = 0; round < 300; round++) {
            List<Voter> voters = IntStream.range(0, 5).mapToObj(i -> new Voter(1, null, random.nextInt(3), random.nextInt(3))).toList();
            for (int term = 2; term < 5; term++) {
                int leaders = 0;
                for (String candidate : List.of("a", "b", "c")) {
                    Request request = new Request(term, candidate, random.nextInt(4), random.nextInt(4));
                    int votes = (int) voters.stream().filter(voter -> random.nextInt(5) > 0 && voter.ask(request)).count();
                    leaders += Majority.elected(votes, 5) ? 1 : 0;
                }
                assertTrue(leaders <= 1, leaders + " leaders in term " + term);
            }
        }
    }
}
