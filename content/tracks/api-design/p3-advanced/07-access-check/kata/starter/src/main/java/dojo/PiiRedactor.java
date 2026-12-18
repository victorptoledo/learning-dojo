package dojo;

import java.util.Map;
import java.util.Set;

public final class PiiRedactor {
    private PiiRedactor() {
    }

    public static Map<String, Object> redact(Map<String, Object> record, Map<String, PiiKind> classification, Set<String> scopes) {
        return record;
    }
}
