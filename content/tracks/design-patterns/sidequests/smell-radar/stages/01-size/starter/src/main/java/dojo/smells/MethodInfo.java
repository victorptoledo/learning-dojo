package dojo.smells;

import java.util.List;

/**
 * What a parser found about one method: its length in lines, parameters, cyclomatic complexity,
 * the fields it reads or writes ("Class.field") and its call expressions ("order.customer().address()").
 */
public record MethodInfo(String name, int lines, int params, int complexity, List<String> uses, List<String> calls) {

    public MethodInfo {
        uses = List.copyOf(uses);
        calls = List.copyOf(calls);
    }
}
