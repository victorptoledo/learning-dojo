package dojo.inventory;

import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

/**
 * A separate bean, so the call from InventoryService goes through its proxy and REQUIRES_NEW
 * really starts a new transaction that rolls back on its own.
 */
@Component
public class ItemReserver {
    private final StockRepository stocks;

    public ItemReserver(StockRepository stocks) {
        this.stocks = stocks;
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
