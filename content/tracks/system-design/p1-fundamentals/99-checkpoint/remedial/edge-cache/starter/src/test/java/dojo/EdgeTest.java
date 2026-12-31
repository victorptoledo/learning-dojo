package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.util.Set;
import org.junit.jupiter.api.Test;

class EdgeTest {
    @Test
    void the_second_visitor_gets_the_copy() {
        Edge edge = new Edge(path -> new Origin.Answer("hello from " + path, 60, Set.of()), Clock.systemUTC());
        assertEquals(new Edge.Reply("hello from /a", Edge.Source.MISS), edge.get("/a"));
        assertEquals(new Edge.Reply("hello from /a", Edge.Source.HIT), edge.get("/a"));
    }
}
