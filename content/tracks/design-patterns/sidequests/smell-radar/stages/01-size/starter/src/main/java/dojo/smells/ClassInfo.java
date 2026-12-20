package dojo.smells;

import java.util.List;

/** A class: its name, its fields and its methods. */
public record ClassInfo(String name, List<String> fields, List<MethodInfo> methods) {

    public ClassInfo {
        fields = List.copyOf(fields);
        methods = List.copyOf(methods);
    }
}
