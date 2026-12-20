package dojo.lifecycle;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.lifecycle.Catalogue.Api;
import dojo.lifecycle.Catalogue.Call;
import dojo.lifecycle.Catalogue.KeyIssued;
import dojo.lifecycle.Catalogue.Maturity;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage1CatalogueTest {

    static final LocalDate TODAY = LocalDate.parse("2026-12-01");

    static Instant at(String time) {
        return Instant.parse("2026-11-0" + time + "Z");
    }

    @Test
    void aHealthyCatalogueHasNoFindings() {
        List<Api> apis = List.of(
                new Api("orders", "checkout", "checkout@shop.example", Maturity.STABLE, LocalDate.parse("2024-01-10"), true, List.of("web")),
                new Api("search", "discovery", "#discovery", Maturity.EXPERIMENTAL, LocalDate.parse("2026-09-02"), false, List.of()));
        assertEquals(List.of(), Catalogue.scorecard(apis, TODAY));
    }

    @Test
    void theScorecardListsWhatTheGuideRequires() {
        List<Api> apis = List.of(
                new Api("stock", "", null, Maturity.BETA, LocalDate.parse("2026-10-01"), false, List.of()),
                new Api("legacy-cart", "checkout", "checkout@shop.example", Maturity.DEPRECATED, LocalDate.parse("2025-05-01"), true,
                        List.of("partner-b", "app", "partner-b")),
                new Api("recommendations", "discovery", "#discovery", Maturity.EXPERIMENTAL, LocalDate.parse("2026-08-01"), false, List.of("web")),
                new Api("labels", "logistics", "ops@shop.example", Maturity.EXPERIMENTAL, LocalDate.parse("2026-09-02"), false, List.of()));
        assertEquals(List.of(
                "legacy-cart: deprecated but still used by app, partner-b",
                "recommendations: experimental for 122 days (promote it or remove it)",
                "stock: no owning team",
                "stock: no contact",
                "stock: BETA without a published contract"), Catalogue.scorecard(apis, TODAY));
    }

    @Test
    void timeToFirstSuccessfulCall() {
        List<KeyIssued> keys = List.of(
                new KeyIssued("acme", at("2T09:00:00")), new KeyIssued("globex", at("2T10:00:00")),
                new KeyIssued("acme", at("3T09:00:00")), new KeyIssued("initech", at("4T08:00:00")));
        List<Call> calls = List.of(
                new Call("acme", at("2T09:04:00"), 401), new Call("acme", at("2T09:12:00"), 200),
                new Call("acme", at("2T09:07:00"), 201),
                new Call("globex", at("2T09:30:00"), 200), new Call("globex", at("3T16:00:00"), 400),
                new Call("globex", at("3T17:45:00"), 204),
                new Call("initech", at("4T08:20:00"), 503), new Call("hooli", at("4T09:00:00"), 200));
        assertEquals(Map.of("acme", Duration.ofMinutes(7), "globex", Duration.ofMinutes(31 * 60 + 45)),
                Catalogue.timeToFirstCall(keys, calls));
        assertEquals(List.of("acme", "globex"), List.copyOf(Catalogue.timeToFirstCall(keys, calls).keySet()));
    }

    @Test
    void percentilesByNearestRank() {
        List<Duration> values = List.of(Duration.ofMinutes(30), Duration.ofMinutes(7), Duration.ofMinutes(12),
                Duration.ofHours(26), Duration.ofMinutes(9));
        assertEquals(Duration.ofMinutes(12), Catalogue.percentile(values, 50));
        assertEquals(Duration.ofHours(26), Catalogue.percentile(values, 90));
        assertEquals(Duration.ofMinutes(7), Catalogue.percentile(values, 1));
        assertEquals(Duration.ofMinutes(30), Catalogue.percentile(values, 80));
        assertThrows(IllegalArgumentException.class, () -> Catalogue.percentile(List.of(), 50));
        assertThrows(IllegalArgumentException.class, () -> Catalogue.percentile(values, 0));
    }
}
