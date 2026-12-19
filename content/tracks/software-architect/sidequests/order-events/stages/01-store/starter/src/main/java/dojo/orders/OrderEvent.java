package dojo.orders;

/** What happened to an order. The aggregate's state is whatever these events add up to. */
public sealed interface OrderEvent {

    String orderId();

    record OrderPlaced(String orderId, String customer) implements OrderEvent {}

    record LineAdded(String orderId, String sku, int quantity, Money unitPrice) implements OrderEvent {}

    record LineRemoved(String orderId, String sku) implements OrderEvent {}

    record OrderConfirmed(String orderId, Money total) implements OrderEvent {}

    record OrderCancelled(String orderId, String reason) implements OrderEvent {}

    record OrderShipped(String orderId) implements OrderEvent {}
}
