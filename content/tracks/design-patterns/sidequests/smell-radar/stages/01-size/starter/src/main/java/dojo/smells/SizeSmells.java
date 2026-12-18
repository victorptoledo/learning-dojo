package dojo.smells;

import java.util.List;

/** Smells you can see by measuring one class. See README.md. */
public final class SizeSmells {

    public static final int LONG_METHOD = 30;
    public static final int MAX_PARAMS = 4;
    public static final int MAX_METHODS = 20;
    public static final int GOD_WMC = 47;
    public static final int GOD_ATFD = 5;

    private SizeSmells() {}

    public static double tcc(ClassInfo type) {
        throw new UnsupportedOperationException("todo: write tcc");
    }

    public static int atfd(ClassInfo type) {
        throw new UnsupportedOperationException("todo: write atfd");
    }

    public static List<Smell> find(List<ClassInfo> classes) {
        throw new UnsupportedOperationException("todo: write find");
    }
}
