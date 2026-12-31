package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class TidyHeapTest {
    @Test
    void both_classes_work() {
        assertEquals(49, ScoreLine.sum("12,7,30"));
        var pile = new Pile<String>();
        pile.push("a");
        pile.push("b");
        assertEquals("b", pile.pop());
        assertEquals(1, pile.size());
    }
}
