package dojo.smells;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2CouplingTest {

    static MethodInfo m(String name, List<String> uses, List<String> calls) {
        return new MethodInfo(name, 5, 0, 1, uses, calls);
    }

    @Test
    void featureEnvy() {
        ClassInfo invoice = new ClassInfo("Invoice", List.of("lines"), List.of(
                m("shippingLabel", List.of("Customer.name", "Customer.street", "Customer.city", "Invoice.lines"), List.of()),
                m("total", List.of("Invoice.lines", "Invoice.lines", "Tax.rate"), List.of()),
                m("tie", List.of("Customer.name", "Customer.city", "Customer.zip", "Invoice.lines", "Invoice.lines", "Invoice.lines"), List.of())));
        assertEquals(List.of(new Smell("feature-envy", "Invoice.shippingLabel", "uses Customer 3x, its own class 1x")),
                CouplingSmells.find(List.of(invoice)));
    }

    @Test
    void theMostUsedForeignClassIsNamedAndTiesGoAlphabetically() {
        ClassInfo report = new ClassInfo("Report", List.of(), List.of(
                m("render", List.of("Order.a", "Order.b", "Order.c", "Customer.a", "Customer.b", "Customer.c"), List.of())));
        assertEquals("uses Customer 3x, its own class 0x", CouplingSmells.find(List.of(report)).get(0).detail());
    }

    @Test
    void messageChains() {
        ClassInfo screen = new ClassInfo("Screen", List.of(), List.of(
                m("show", List.of(), List.of("order.customer().address().city()", "order.total()", "a.b().c()"))));
        assertEquals(List.of(new Smell("message-chain", "Screen.show", "order.customer().address().city()")),
                CouplingSmells.find(List.of(screen)));
    }

    @Test
    void inappropriateIntimacy() {
        ClassInfo order = new ClassInfo("Order", List.of(), List.of(
                m("a", List.of("Payment.state", "Payment.amount"), List.of())));
        ClassInfo payment = new ClassInfo("Payment", List.of(), List.of(
                m("b", List.of("Order.status"), List.of()),
                m("c", List.of("Order.lines"), List.of())));
        ClassInfo log = new ClassInfo("Log", List.of(), List.of(m("d", List.of("Order.status", "Order.lines"), List.of())));
        assertEquals(List.of(new Smell("inappropriate-intimacy", "Order<->Payment", "2 and 2 accesses")),
                CouplingSmells.find(List.of(payment, log, order)));
    }
}
