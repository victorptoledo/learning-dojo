package dojo;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

/**
 * The mediator between cells: cells never talk to each other; the sheet knows who depends on
 * whom and recalculates in order. It is also the originator of snapshots (Memento).
 */
public final class Sheet {
    private static final Pattern NAME = Pattern.compile("[A-Z][1-9][0-9]?");
    private static final Pattern NUMBER = Pattern.compile("-?[0-9]+(\\.[0-9]+)?");

    private final Map<String, Cell> cells = new HashMap<>();
    private final Styles styles = new Styles();
    private final Map<String, Style> styled = new HashMap<>();

    /** Sets a cell to a number, a formula starting with '=', or "" to clear it. Returns the cells whose value changed, each after the cells it depends on. */
    public List<String> set(String name, String input) {
        checkName(name);
        Cell cell = parseCell(input);
        Cell previous = cells.get(name);
        double oldValue = value(name);
        put(name, cell);
        if (cell != null && reaches(name, name, new HashSet<>())) {
            put(name, previous);
            throw new IllegalArgumentException("the formula of " + name + " would refer to itself");
        }
        List<String> order = affected(name);
        Map<String, Double> before = new HashMap<>();
        for (String each : order) before.put(each, each.equals(name) ? oldValue : value(each));
        for (String each : order) recompute(each);
        List<String> changed = new ArrayList<>();
        for (String each : order) {
            if (Double.compare(before.get(each), value(each)) != 0) changed.add(each);
        }
        return changed;
    }

    public double value(String name) {
        Cell cell = cells.get(name);
        return cell == null ? 0 : cell.value;
    }

    public String input(String name) {
        Cell cell = cells.get(name);
        return cell == null ? "" : cell.input;
    }

    public Snapshot save() {
        Map<String, String> inputs = new HashMap<>();
        cells.forEach((name, cell) -> inputs.put(name, cell.input));
        return new Snapshot(inputs, styled);
    }

    public void restore(Snapshot snapshot) {
        cells.clear();
        snapshot.inputs.forEach((name, input) -> cells.put(name, parseCell(input)));
        styled.clear();
        styled.putAll(snapshot.styles);
        Set<String> done = new HashSet<>();
        for (String name : cells.keySet()) evaluate(name, done);
    }

    public void style(String name, boolean bold, String color) {
        checkName(name);
        styled.put(name, styles.of(bold, color));
    }

    public Style styleOf(String name) {
        return styled.getOrDefault(name, styles.plain());
    }

    public int distinctStyles() {
        return styles.count();
    }

    private void put(String name, Cell cell) {
        if (cell == null) cells.remove(name);
        else cells.put(name, cell);
    }

    private static void checkName(String name) {
        if (!NAME.matcher(name).matches()) {
            throw new IllegalArgumentException("not a cell name: " + name);
        }
    }

    private static Cell parseCell(String input) {
        if (input.isEmpty()) return null;
        if (input.startsWith("=")) return new Cell(input, Formula.parse(input.substring(1)));
        if (NUMBER.matcher(input).matches()) return new Cell(input, new Num(Double.parseDouble(input)));
        throw new IllegalArgumentException("a cell holds a number or a formula starting with '=': " + input);
    }

    /** Whether target is reachable from the formula of from. */
    private boolean reaches(String from, String target, Set<String> seen) {
        Cell cell = cells.get(from);
        if (cell == null) return false;
        for (String ref : cell.formula.refs()) {
            if (ref.equals(target)) return true;
            if (seen.add(ref) && reaches(ref, target, seen)) return true;
        }
        return false;
    }

    /** The changed cell and everything that depends on it, each after its own inputs. */
    private List<String> affected(String start) {
        Set<String> dirty = new HashSet<>();
        collect(start, dirty);
        LinkedHashSet<String> order = new LinkedHashSet<>();
        for (String name : dirty) visit(name, dirty, order);
        return new ArrayList<>(order);
    }

    private void collect(String name, Set<String> dirty) {
        if (!dirty.add(name)) return;
        cells.forEach((other, cell) -> {
            if (cell.formula.refs().contains(name)) collect(other, dirty);
        });
    }

    private void visit(String name, Set<String> dirty, LinkedHashSet<String> order) {
        if (order.contains(name)) return;
        Cell cell = cells.get(name);
        if (cell != null) {
            for (String ref : cell.formula.refs()) {
                if (dirty.contains(ref)) visit(ref, dirty, order);
            }
        }
        order.add(name);
    }

    private void recompute(String name) {
        Cell cell = cells.get(name);
        if (cell != null) cell.value = cell.formula.eval(this::value);
    }

    private void evaluate(String name, Set<String> done) {
        if (!done.add(name)) return;
        Cell cell = cells.get(name);
        if (cell == null) return;
        for (String ref : cell.formula.refs()) evaluate(ref, done);
        recompute(name);
    }
}
