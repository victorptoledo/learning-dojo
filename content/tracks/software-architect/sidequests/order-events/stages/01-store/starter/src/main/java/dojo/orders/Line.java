package dojo.orders;

/** One line of an order: a product, how many, and the price of one. */
public record Line(String sku, int quantity, Money unitPrice) {}
