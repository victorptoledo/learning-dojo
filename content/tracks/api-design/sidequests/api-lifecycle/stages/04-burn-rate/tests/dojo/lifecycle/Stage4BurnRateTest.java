package dojo.lifecycle;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage4BurnRateTest {

    private final BurnRate slo = new BurnRate(0.999);

    private void steady(long from, long to, long perMinute, long errorsPerMinute) {
        for (long m = from; m <= to; m++) {
            slo.record(m, perMinute, errorsPerMinute);
        }
    }

    @Test
    void burnRateIsTheErrorRatioOverTheAllowedRatio() {
        steady(1, 60, 1000, 1);
        assertEquals(1.0, slo.burnRate(60, 60));
        steady(61, 65, 1000, 20);
        assertEquals(20.0, slo.burnRate(65, 5));
        assertEquals(0.0, new BurnRate(0.99).burnRate(10, 5));
    }

    @Test
    void windowsEndAtNowAndExcludeTheirStart() {
        slo.record(10, 100, 100);
        slo.record(11, 100, 0);
        assertEquals(500.0, slo.burnRate(11, 2));
        assertEquals(0.0, slo.burnRate(11, 1));
        assertEquals(0.0, slo.burnRate(9, 5));
    }

    @Test
    void aShortSpikeOnlyOpensATicket() {
        steady(1, 55, 1000, 0);
        steady(56, 60, 1000, 30);
        assertEquals(30.0, slo.burnRate(60, 5));
        assertEquals(2.5, slo.burnRate(60, 60));
        assertEquals(List.of("ticket: 4320m/360m at 1.0x"), slo.alerts(60));
    }

    @Test
    void aSustainedOutagePages() {
        steady(1, 60, 1000, 20);
        assertEquals(List.of("page: 60m/5m at 14.4x", "page: 360m/30m at 6.0x", "ticket: 4320m/360m at 1.0x"), slo.alerts(60));
    }

    @Test
    void anOutageThatEndedStopsPaging() {
        steady(1, 60, 1000, 20);
        steady(61, 70, 1000, 0);
        assertEquals(List.of("page: 360m/30m at 6.0x", "ticket: 4320m/360m at 1.0x"), slo.alerts(70));
    }

    @Test
    void aSlowLeakOpensATicket() {
        steady(1, 400, 1000, 2);
        assertEquals(List.of("ticket: 4320m/360m at 1.0x"), slo.alerts(400));
    }

    @Test
    void budgetRemaining() {
        assertEquals(1.0, slo.budgetRemaining(100));
        steady(1, 100, 1000, 0);
        slo.record(100, 0, 0);
        slo.record(50, 0, 0);
        steady(101, 110, 1000, 25);
        assertEquals(-1.273, slo.budgetRemaining(110));
        assertEquals(1.0, slo.budgetRemaining(110 + BurnRate.BUDGET_WINDOW));
    }

    @Test
    void badInput() {
        assertThrows(IllegalArgumentException.class, () -> new BurnRate(1));
        assertThrows(IllegalArgumentException.class, () -> slo.record(1, 5, 6));
    }
}
