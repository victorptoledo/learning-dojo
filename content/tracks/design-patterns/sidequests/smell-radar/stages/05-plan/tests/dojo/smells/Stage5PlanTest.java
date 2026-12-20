package dojo.smells;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.smells.RefactoringPlan.Hotspot;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage5PlanTest {

    static MethodInfo m(String name, int lines, int params, int complexity, List<String> uses, List<String> calls) {
        return new MethodInfo(name, lines, params, complexity, uses, calls);
    }

    static final ClassInfo ORDER = new ClassInfo("Order", List.of("lines"), List.of(
            m("price", 45, 6, 12, List.of("Order.lines", "Customer.tier", "Customer.country", "Customer.vat"), List.of()),
            m("ship", 10, 1, 3, List.of("Order.lines"), List.of("customer.address().country().code()"))));
    static final ClassInfo CUSTOMER = new ClassInfo("Customer", List.of("tier"), List.of(
            m("tier", 3, 0, 1, List.of("Customer.tier"), List.of())));
    static final ClassInfo REPORT = new ClassInfo("Report", List.of(), List.of(
            m("render", 20, 1, 10, List.of(), List.of())));
    static final ClassInfo LEGACY = new ClassInfo("Legacy", List.of(), List.of(
            m("run", 200, 9, 60, List.of(), List.of())));

    static final List<Commit> LOG = List.of(
            new Commit("c1", List.of("Order", "Customer")),
            new Commit("c2", List.of("Order")),
            new Commit("c3", List.of("Order", "Report")),
            new Commit("c4", List.of("Report")));

    static List<Smell> allSmells(List<ClassInfo> classes) {
        List<Smell> smells = new ArrayList<>(SizeSmells.find(classes));
        smells.addAll(CouplingSmells.find(classes));
        return smells;
    }

    @Test
    void hotspotsRankComplexityTimesChurn() {
        List<ClassInfo> classes = List.of(ORDER, CUSTOMER, REPORT, LEGACY);
        List<Hotspot> plan = RefactoringPlan.plan(classes, LOG, allSmells(classes), 10);
        assertEquals(List.of(
                new Hotspot("Order", 15, 3, 45,
                        List.of("feature-envy", "long-method", "long-parameter-list", "message-chain"),
                        List.of("Extract Method", "Introduce Parameter Object", "Move Method", "Hide Delegate")),
                new Hotspot("Report", 10, 2, 20, List.of(), List.of()),
                new Hotspot("Customer", 1, 1, 1, List.of(), List.of())), plan);
    }

    @Test
    void codeThatNeverChangesCanWait() {
        List<ClassInfo> classes = List.of(LEGACY);
        assertEquals(List.of(), RefactoringPlan.plan(classes, LOG, allSmells(classes), 10));
    }

    @Test
    void topLimitsThePlanAndMovesAreNotRepeated() {
        List<Smell> smells = List.of(
                new Smell("long-method", "Order.price", ""),
                new Smell("duplicated-code", "Order", ""),
                new Smell("inappropriate-intimacy", "Customer<->Order", ""),
                new Smell("god-class", "Order", ""),
                new Smell("large-class", "OrderLine", ""));
        List<Hotspot> plan = RefactoringPlan.plan(List.of(ORDER, REPORT), LOG, smells, 1);
        assertEquals(1, plan.size());
        assertEquals(List.of("Extract Class", "Extract Method", "Move Field"), plan.get(0).refactorings());
        assertEquals(List.of("duplicated-code", "god-class", "inappropriate-intimacy", "long-method"), plan.get(0).smells());
    }
}
