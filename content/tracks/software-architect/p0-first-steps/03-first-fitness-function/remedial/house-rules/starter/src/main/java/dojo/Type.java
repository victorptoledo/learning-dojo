package dojo;

import java.util.Set;

public record Type(String pkg, String name, Kind kind, Set<String> annotations) {
    public enum Kind {
        CLASS,
        INTERFACE,
        RECORD,
        ENUM
    }
}
