package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class CanaryJudgeTest {
    @Test
    void a_healthy_canary_is_promoted() {
        Window baseline = new Window(1_000, 10, new long[] {100, 120, 140});
        Window canary = new Window(1_000, 11, new long[] {100, 125, 145});
        assertEquals(new Verdict(Decision.PROMOTE, List.of()),
                CanaryJudge.judge(baseline, canary, new Thresholds(500, 0.01, 0.2)));
    }

    @Test
    void a_legacy_order_is_translated() {
        Map<String, String> legacy = Map.of("ORD_ID", "A-1001  ", "CUST_NM", "ACME LTD            ", "STAT_CD", "C", "AMT", "000012345");
        assertEquals(new Order("A-1001", "ACME LTD", OrderStatus.CLOSED, 12_345), LegacyOrderTranslator.translate(legacy));
    }
}
