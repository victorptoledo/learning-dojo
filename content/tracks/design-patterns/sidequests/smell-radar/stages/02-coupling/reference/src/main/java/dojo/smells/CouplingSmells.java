package dojo.smells;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/** Smells between classes: methods that want to live elsewhere, chains, and classes too close to each other. */
public final class CouplingSmells {

    public static final int ENVY_MIN = 3;
    public static final int CHAIN_LINKS = 3;
    public static final int INTIMACY_MIN = 2;

    private CouplingSmells() {}

    public static List<Smell> find(List<ClassInfo> classes) {
        List<Smell> smells = new ArrayList<>();
        Map<String, Map<String, Integer>> accesses = new TreeMap<>();
        for (ClassInfo type : classes) {
            Map<String, Integer> byOwner = accesses.computeIfAbsent(type.name(), k -> new TreeMap<>());
            for (MethodInfo method : type.methods()) {
                String where = type.name() + "." + method.name();
                Map<String, Integer> counts = new TreeMap<>();
                for (String use : method.uses()) {
                    String owner = SizeSmells.owner(use);
                    counts.merge(owner, 1, Integer::sum);
                    if (!owner.equals(type.name())) {
                        byOwner.merge(owner, 1, Integer::sum);
                    }
                }
                int own = counts.getOrDefault(type.name(), 0);
                String envied = null;
                int most = 0;
                for (Map.Entry<String, Integer> e : counts.entrySet()) {
                    if (!e.getKey().equals(type.name()) && e.getValue() > most) {
                        envied = e.getKey();
                        most = e.getValue();
                    }
                }
                if (envied != null && most >= ENVY_MIN && most > own) {
                    smells.add(new Smell("feature-envy", where, "uses " + envied + " " + most + "x, its own class " + own + "x"));
                }
                for (String call : method.calls()) {
                    long links = call.chars().filter(ch -> ch == '.').count();
                    if (links >= CHAIN_LINKS) {
                        smells.add(new Smell("message-chain", where, call));
                    }
                }
            }
        }
        for (String a : accesses.keySet()) {
            for (Map.Entry<String, Integer> e : accesses.get(a).entrySet()) {
                String b = e.getKey();
                if (a.compareTo(b) < 0 && accesses.containsKey(b)) {
                    int back = accesses.get(b).getOrDefault(a, 0);
                    if (e.getValue() >= INTIMACY_MIN && back >= INTIMACY_MIN) {
                        smells.add(new Smell("inappropriate-intimacy", a + "<->" + b, e.getValue() + " and " + back + " accesses"));
                    }
                }
            }
        }
        return smells;
    }
}
