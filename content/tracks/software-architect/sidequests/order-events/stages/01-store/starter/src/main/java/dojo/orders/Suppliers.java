package dojo.orders;

import java.util.List;
import java.util.Set;
import java.util.concurrent.CompletableFuture;

/** The suppliers a buyer asks for prices (used in stage 4). Each one speaks its own format. */
public final class Suppliers {

    private Suppliers() {}

    /** A supplier's own answer: the price as text with a decimal comma, such as "12,50", and its currency. */
    public record SupplierQuote(String sku, String price, String currency) {}

    public interface Supplier {
        String name();

        /** The product categories this supplier sells, such as "books". */
        Set<String> categories();

        /** Asks for prices; the future may complete late, fail, or leave out a SKU it does not stock. */
        CompletableFuture<List<SupplierQuote>> quote(List<String> skus);
    }
}
