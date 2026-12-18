package dojo;

import java.util.HashSet;
import java.util.Set;

public final class RelationGraph {
    private final Set<String> tuples = new HashSet<>();

    public void write(String object, String relation, String subject) {
        tuples.add(object + "#" + relation + "@" + subject);
    }

    public void delete(String object, String relation, String subject) {
        tuples.remove(object + "#" + relation + "@" + subject);
    }

    public boolean check(String object, String relation, String user) {
        return tuples.contains(object + "#" + relation + "@" + user);
    }
}
