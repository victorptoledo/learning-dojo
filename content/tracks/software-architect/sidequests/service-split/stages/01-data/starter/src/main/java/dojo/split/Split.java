package dojo.split;

import java.util.List;
import java.util.Map;
import java.util.Set;

/** Measures a candidate split of a monolith's modules into services. See README.md. */
public final class Split {

    public static final int NETWORK_MS = 5;

    /** {@code serviceOf} maps each module name to the service it would move to. */
    public Split(List<Module> modules, Map<String, String> serviceOf) {
        throw new UnsupportedOperationException("todo: check and keep the split");
    }

    public String service(String module) {
        throw new UnsupportedOperationException("todo: write service");
    }

    public Set<String> services() {
        throw new UnsupportedOperationException("todo: write services");
    }

    public List<String> dataFindings() {
        throw new UnsupportedOperationException("todo: write dataFindings");
    }
}
