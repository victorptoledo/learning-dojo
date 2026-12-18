package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.audit.AuditEntry;
import dojo.audit.AuditLog;
import dojo.inventory.InventoryService;
import dojo.inventory.Stock;
import dojo.inventory.StockRepository;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class AuditTest {
    @Autowired
    InventoryService inventory;
    @Autowired
    StockRepository stocks;
    @Autowired
    AuditLog audit;

    @Test
    void reserving_is_audited() {
        stocks.save(new Stock("fig", 3));
        audit.clear();
        inventory.reserve("fig", 1);
        assertEquals(List.of(new AuditEntry("InventoryService.reserve", List.of("fig", 1), "ok")), audit.entries());
    }
}
