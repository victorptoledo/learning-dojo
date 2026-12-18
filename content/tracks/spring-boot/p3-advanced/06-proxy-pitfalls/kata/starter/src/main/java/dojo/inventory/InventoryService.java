package dojo.inventory;

import dojo.audit.Audited;
import dojo.retry.RetryOnConflict;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

@Service
public class InventoryService {
    private final StockRepository stocks;
    private final ConflictSimulator conflicts;
    private final TransactionProbe probe;

    public InventoryService(StockRepository stocks, ConflictSimulator conflicts, TransactionProbe probe) {
        this.stocks = stocks;
        this.conflicts = conflicts;
        this.probe = probe;
    }

    @Audited
    @RetryOnConflict
    @Transactional
    public void reserve(String sku, int quantity) {
        probe.watch();
        conflicts.maybeConflict(sku);
        Stock stock = stocks.findById(sku).orElseThrow(() -> new OutOfStockException(sku));
        if (stock.getAvailable() < quantity) {
            throw new OutOfStockException(sku);
        }
        stock.setAvailable(stock.getAvailable() - quantity);
    }

    @Audited
    @RetryOnConflict(attempts = 5)
    @Transactional
    public void restock(String sku, int quantity) {
        probe.watch();
        conflicts.maybeConflict(sku);
        Stock stock = stocks.findById(sku).orElseGet(() -> stocks.save(new Stock(sku, 0)));
        stock.setAvailable(stock.getAvailable() + quantity);
    }

    /** Reserves each item on its own: one missing item must not undo, or corrupt, the others. Returns the skus that failed. */
    @Transactional
    public List<String> reserveAll(Map<String, Integer> items) {
        List<String> failed = new ArrayList<>();
        items.forEach((sku, quantity) -> {
            try {
                reserveOne(sku, quantity);
            } catch (OutOfStockException e) {
                failed.add(sku);
            }
        });
        return failed;
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void reserveOne(String sku, int quantity) {
        Stock stock = stocks.findById(sku).orElseThrow(() -> new OutOfStockException(sku));
        stock.setAvailable(stock.getAvailable() - quantity);
        stocks.flush();
        if (stock.getAvailable() < 0) {
            throw new OutOfStockException(sku);
        }
    }
}
