package dojo.guard;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.guard.Radar.Blip;
import dojo.guard.Radar.Ring;
import dojo.guard.Radar.Usage;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class Stage1RadarTest {

    static Blip blip(String name, Ring ring) {
        return new Blip(name, "tools", ring, ring == Ring.HOLD ? "replaced by " + name + " 2" : "");
    }

    static Radar twoEditions() {
        Radar r = new Radar();
        r.publish("2026-05", List.of(blip("Kafka", Ring.TRIAL), blip("Struts", Ring.TRIAL), blip("Bun", Ring.ASSESS),
                blip("Ant", Ring.ASSESS), blip("Deno", Ring.TRIAL)));
        r.publish("2026-11", List.of(blip("Kafka", Ring.ADOPT), new Blip("Struts", "frameworks", Ring.HOLD, "end of life"),
                blip("Bun", Ring.ASSESS), blip("Deno", Ring.TRIAL), blip("Valkey", Ring.TRIAL)));
        return r;
    }

    static String problems(Runnable r) {
        return assertThrows(IllegalArgumentException.class, r::run).getMessage();
    }

    @Test
    void theLatestEditionSaysTheRing() {
        Radar r = twoEditions();
        assertEquals(Ring.ADOPT, r.ring("Kafka"));
        assertEquals(Ring.HOLD, r.ring("Struts"));
        assertNull(r.ring("Ant"));
        assertNull(new Radar().ring("Kafka"));
    }

    @Test
    void movementsBetweenTheLastTwoEditions() {
        assertEquals(List.of("Kafka: TRIAL -> ADOPT", "Struts: TRIAL -> HOLD", "gone: Ant", "new: Valkey (TRIAL)"),
                twoEditions().movements().stream().sorted().toList());
        assertEquals(List.of("gone: Ant", "Kafka: TRIAL -> ADOPT", "Struts: TRIAL -> HOLD", "new: Valkey (TRIAL)"),
                twoEditions().movements());
        Radar first = new Radar();
        first.publish("2026-05", List.of(blip("Kafka", Ring.TRIAL)));
        assertEquals(List.of("new: Kafka (TRIAL)"), first.movements());
        assertEquals(List.of(), new Radar().movements());
    }

    @Test
    void anEditionThatBreaksTheRulesIsRefusedWhole() {
        Radar r = twoEditions();
        assertEquals("Bun: cannot go from ASSESS to ADOPT in one edition; Rust: new entries start at TRIAL or below; "
                + "Mongo: HOLD needs a reason; Deno: listed twice",
                problems(() -> r.publish("2027-05", List.of(blip("Bun", Ring.ADOPT), blip("Rust", Ring.ADOPT),
                        new Blip("Mongo", "data", Ring.HOLD, " "), blip("Deno", Ring.TRIAL), blip("Deno", Ring.ADOPT)))));
        assertEquals(Ring.ASSESS, r.ring("Bun"));
        assertEquals("edition 2026-11 is not after 2026-11", problems(() -> r.publish("2026-11", List.of())));
        r.publish("2027-05", List.of(blip("Kafka", Ring.HOLD), blip("Bun", Ring.TRIAL)));
        assertEquals(Ring.HOLD, r.ring("Kafka"));
    }

    @Test
    void projectsAreCheckedAgainstTheRadar() {
        Radar r = twoEditions();
        List<Usage> usages = List.of(
                new Usage("billing", "Kafka"), new Usage("billing", "Struts"), new Usage("search", "Bun"),
                new Usage("search", "Ant"), new Usage("legacy", "Struts"),
                new Usage("a", "Deno"), new Usage("b", "Deno"), new Usage("c", "Deno"), new Usage("d", "Deno"),
                new Usage("a", "Valkey"), new Usage("a", "Deno"));
        assertEquals(List.of(
                "Deno is on TRIAL in 4 projects (at most 3)",
                "billing uses Struts (HOLD: end of life)",
                "search uses Ant (not on the radar)",
                "search uses Bun (ASSESS: spikes only)"), r.check(usages, Set.of("legacy:Struts")));
    }
}
