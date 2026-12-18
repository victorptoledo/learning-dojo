package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.audit.AuditEntry;
import dojo.audit.AuditLog;
import dojo.inventory.ConflictSimulator;
import dojo.inventory.InventoryService;
import dojo.inventory.OutOfStockException;
import dojo.inventory.Stock;
import dojo.inventory.StockRepository;
import dojo.inventory.TransactionProbe;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.orm.ObjectOptimisticLockingFailureException;

@SpringBootTest(properties = {"logging.level.root=off", "spring.jmx.enabled=false"})
class ProxyPitfallsGradingTest {
    @Autowired
    InventoryService inventory;
    @Autowired
    StockRepository stocks;
    @Autowired
    ConflictSimulator conflicts;
    @Autowired
    TransactionProbe probe;
    @Autowired
    AuditLog audit;

    @BeforeEach
    void reset() {
        stocks.deleteAll();
        stocks.saveAll(List.of(new Stock("apple", 10), new Stock("pear", 1), new Stock("plum", 5)));
        conflicts.failNext(0);
        probe.reset();
        audit.clear();
    }

    int available(String sku) {
        return stocks.findById(sku).orElseThrow().getAvailable();
    }

    @Test
    void a_successful_call_is_audited_once_with_its_arguments() {
        inventory.reserve("apple", 3);
        assertEquals(List.of(new AuditEntry("InventoryService.reserve", List.of("apple", 3), "ok")), audit.entries());
        assertEquals(7, available("apple"));
    }

    @Test
    void a_failed_call_is_audited_with_the_exception_and_still_throws() {
        assertThrows(OutOfStockException.class, () -> inventory.reserve("pear", 2));
        assertEquals(List.of(new AuditEntry("InventoryService.reserve", List.of("pear", 2), "OutOfStockException")), audit.entries());
    }

    @Test
    void methods_without_the_annotation_are_not_audited() {
        inventory.reserveAll(Map.of("apple", 1));
        assertEquals(List.of(), audit.entries());
    }

    @Test
    void conflicts_are_retried_each_in_a_fresh_transaction() {
        conflicts.failNext(2);
        inventory.reserve("apple", 4);
        assertEquals(3, probe.attempts());
        assertEquals(2, probe.rollbacks(), "each failed attempt must roll its own transaction back");
        assertEquals(1, probe.commits());
        assertEquals(6, available("apple"));
        assertEquals(1, audit.entries().size(), "the audit sees one call, not one per attempt");
    }

    @Test
    void retries_stop_at_the_annotated_number_of_attempts() {
        conflicts.failNext(5);
        assertThrows(ObjectOptimisticLockingFailureException.class, () -> inventory.reserve("apple", 1));
        assertEquals(3, probe.attempts());
        assertEquals(3, probe.rollbacks());
        assertEquals(10, available("apple"));
        assertEquals("ObjectOptimisticLockingFailureException", audit.entries().getFirst().outcome());
    }

    @Test
    void the_number_of_attempts_comes_from_the_annotation() {
        conflicts.failNext(4);
        inventory.restock("plum", 5);
        assertEquals(5, probe.attempts());
        assertEquals(10, available("plum"));
    }

    @Test
    void other_failures_are_not_retried() {
        assertThrows(OutOfStockException.class, () -> inventory.reserve("pear", 2));
        assertEquals(1, probe.attempts());
    }

    @Test
    void reserve_all_keeps_the_good_items_and_leaves_the_missing_one_untouched() {
        Map<String, Integer> items = new LinkedHashMap<>();
        items.put("apple", 2);
        items.put("pear", 5);
        items.put("plum", 1);
        assertEquals(List.of("pear"), inventory.reserveAll(items));
        assertEquals(8, available("apple"));
        assertEquals(1, available("pear"), "the failed item must be rolled back, not left negative");
        assertEquals(4, available("plum"));
    }
}
