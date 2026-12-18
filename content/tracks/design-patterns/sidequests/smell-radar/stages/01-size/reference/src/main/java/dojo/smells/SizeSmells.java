package dojo.smells;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Smells you can see by measuring one class. See README.md. */
public final class SizeSmells {

    public static final int LONG_METHOD = 30;
    public static final int MAX_PARAMS = 4;
    public static final int MAX_METHODS = 20;
    public static final int GOD_WMC = 47;
    public static final int GOD_ATFD = 5;

    private SizeSmells() {}

    static String owner(String use) {
        return use.substring(0, use.lastIndexOf('.'));
    }

    static Set<String> ownFields(ClassInfo type, MethodInfo method) {
        Set<String> own = new HashSet<>();
        for (String use : method.uses()) {
            if (owner(use).equals(type.name())) {
                own.add(use);
            }
        }
        return own;
    }

    /** Tight class cohesion: the share of method pairs that use at least one field of the class in common. */
    public static double tcc(ClassInfo type) {
        List<MethodInfo> methods = type.methods();
        int pairs = methods.size() * (methods.size() - 1) / 2;
        if (pairs == 0) {
            return 1.0;
        }
        int connected = 0;
        for (int i = 0; i < methods.size(); i++) {
            Set<String> a = ownFields(type, methods.get(i));
            for (int j = i + 1; j < methods.size(); j++) {
                Set<String> b = ownFields(type, methods.get(j));
                if (a.stream().anyMatch(b::contains)) {
                    connected++;
                }
            }
        }
        return (double) connected / pairs;
    }

    /** Access to foreign data: how many distinct fields of other classes the class uses. */
    public static int atfd(ClassInfo type) {
        Set<String> foreign = new HashSet<>();
        for (MethodInfo method : type.methods()) {
            for (String use : method.uses()) {
                if (!owner(use).equals(type.name())) {
                    foreign.add(use);
                }
            }
        }
        return foreign.size();
    }

    public static List<Smell> find(List<ClassInfo> classes) {
        List<Smell> smells = new ArrayList<>();
        for (ClassInfo type : classes) {
            int wmc = type.methods().stream().mapToInt(MethodInfo::complexity).sum();
            int atfd = atfd(type);
            double tcc = tcc(type);
            if (wmc >= GOD_WMC && atfd > GOD_ATFD && tcc < 1.0 / 3) {
                smells.add(new Smell("god-class", type.name(),
                        String.format(java.util.Locale.ROOT, "WMC %d, ATFD %d, TCC %.2f", wmc, atfd, tcc)));
            } else if (type.methods().size() > MAX_METHODS) {
                smells.add(new Smell("large-class", type.name(), type.methods().size() + " methods"));
            }
            for (MethodInfo method : type.methods()) {
                String where = type.name() + "." + method.name();
                if (method.lines() > LONG_METHOD) {
                    smells.add(new Smell("long-method", where, method.lines() + " lines"));
                }
                if (method.params() > MAX_PARAMS) {
                    smells.add(new Smell("long-parameter-list", where, method.params() + " parameters"));
                }
            }
        }
        return smells;
    }
}
