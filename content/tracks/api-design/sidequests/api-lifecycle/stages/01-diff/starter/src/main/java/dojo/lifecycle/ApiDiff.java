package dojo.lifecycle;

import java.util.List;

/** Compares two versions of an API description. See README.md. */
public final class ApiDiff {

    private ApiDiff() {}

    public static List<Change> diff(List<Operation> before, List<Operation> after) {
        throw new UnsupportedOperationException("todo: write diff");
    }
}
