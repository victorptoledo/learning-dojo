package dojo.smells;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage1SizeTest {

    static MethodInfo m(String name, int lines, int params, int complexity, List<String> uses) {
        return new MethodInfo(name, lines, params, complexity, uses, List.of());
    }

    static final ClassInfo CART = new ClassInfo("Cart", List.of("items", "coupon"), List.of(
            m("add", 5, 1, 1, List.of("Cart.items")),
            m("total", 12, 0, 3, List.of("Cart.items", "Cart.coupon")),
            m("applyCoupon", 4, 1, 1, List.of("Cart.coupon")),
            m("checkout", 41, 6, 9, List.of("Cart.items", "Customer.email"))));

    @Test
    void tccCountsMethodPairsSharingAField() {
        assertEquals(4.0 / 6, SizeSmells.tcc(CART), 1e-9);
        assertEquals(1.0, SizeSmells.tcc(new ClassInfo("Empty", List.of(), List.of())));
        ClassInfo apart = new ClassInfo("Apart", List.of("a", "b"), List.of(
                m("x", 1, 0, 1, List.of("Apart.a")), m("y", 1, 0, 1, List.of("Apart.b")), m("z", 1, 0, 1, List.of())));
        assertEquals(0.0, SizeSmells.tcc(apart));
    }

    @Test
    void atfdCountsDistinctForeignFields() {
        assertEquals(1, SizeSmells.atfd(CART));
        ClassInfo nosy = new ClassInfo("Nosy", List.of(), List.of(
                m("a", 1, 0, 1, List.of("Order.total", "Order.total", "Customer.name")),
                m("b", 1, 0, 1, List.of("Customer.name", "com.shop.Address.city"))));
        assertEquals(3, SizeSmells.atfd(nosy));
    }

    @Test
    void methodSmells() {
        assertEquals(List.of(
                new Smell("long-method", "Cart.checkout", "41 lines"),
                new Smell("long-parameter-list", "Cart.checkout", "6 parameters")), SizeSmells.find(List.of(CART)));
    }

    @Test
    void thresholdsAreStrict() {
        ClassInfo edge = new ClassInfo("Edge", List.of(), List.of(m("ok", 30, 4, 1, List.of())));
        assertEquals(List.of(), SizeSmells.find(List.of(edge)));
    }

    @Test
    void aClassWithTooManyMethods() {
        List<MethodInfo> methods = new ArrayList<>();
        for (int i = 0; i < 21; i++) {
            methods.add(m("get" + i, 3, 0, 1, List.of("Bean.f" + i)));
        }
        assertEquals(List.of(new Smell("large-class", "Bean", "21 methods")), SizeSmells.find(List.of(new ClassInfo("Bean", List.of(), methods))));
    }

    @Test
    void aGodClassIsComplexNosyAndIncoherent() {
        List<MethodInfo> methods = new ArrayList<>();
        for (int i = 0; i < 6; i++) {
            methods.add(m("handle" + i, 20, 1, 8, List.of("Manager.state" + i, "Order.f" + i)));
        }
        ClassInfo manager = new ClassInfo("Manager", List.of(), methods);
        assertEquals(List.of(new Smell("god-class", "Manager", "WMC 48, ATFD 6, TCC 0.00")), SizeSmells.find(List.of(manager)));
        methods.set(5, m("handle5", 20, 1, 6, List.of("Manager.state5", "Order.f5")));
        assertEquals(List.of(), SizeSmells.find(List.of(new ClassInfo("Manager", List.of(), methods))));
    }
}
