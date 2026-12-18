package dojo.smells;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/** Finds copied code: runs of at least `minLines` equal lines, once whitespace and comments are ignored. */
public final class Duplicates {

    public record Clone(String fileA, int lineA, String fileB, int lineB, int length) {}

    private record Line(String text, int number) {}

    private record Position(String file, int index) {}

    private Duplicates() {}

    private static List<Line> normalize(List<String> source) {
        List<Line> lines = new ArrayList<>();
        for (int i = 0; i < source.size(); i++) {
            String text = source.get(i).strip().replaceAll("\\s+", " ");
            if (!text.isEmpty() && !text.startsWith("//")) {
                lines.add(new Line(text, i + 1));
            }
        }
        return lines;
    }

    public static List<Clone> find(Map<String, List<String>> files, int minLines) {
        if (minLines < 1) {
            throw new IllegalArgumentException("minLines must be positive");
        }
        Map<String, List<Line>> code = new TreeMap<>();
        files.forEach((name, source) -> code.put(name, normalize(source)));
        Map<String, List<Position>> windows = new LinkedHashMap<>();
        code.forEach((name, lines) -> {
            for (int i = 0; i + minLines <= lines.size(); i++) {
                StringBuilder key = new StringBuilder();
                for (int k = i; k < i + minLines; k++) {
                    key.append(lines.get(k).text()).append('\n');
                }
                windows.computeIfAbsent(key.toString(), k -> new ArrayList<>()).add(new Position(name, i));
            }
        });
        List<Clone> clones = new ArrayList<>();
        for (List<Position> positions : windows.values()) {
            for (int x = 0; x < positions.size(); x++) {
                for (int y = x + 1; y < positions.size(); y++) {
                    Position a = positions.get(x);
                    Position b = positions.get(y);
                    List<Line> la = code.get(a.file());
                    List<Line> lb = code.get(b.file());
                    boolean same = a.file().equals(b.file());
                    if (same && b.index() < a.index() + minLines) {
                        continue;
                    }
                    if (a.index() > 0 && b.index() > 0 && la.get(a.index() - 1).text().equals(lb.get(b.index() - 1).text())
                            && !(same && b.index() - 1 < a.index() - 1 + minLines)) {
                        continue;
                    }
                    int length = minLines;
                    while (a.index() + length < la.size() && b.index() + length < lb.size()
                            && la.get(a.index() + length).text().equals(lb.get(b.index() + length).text())
                            && !(same && a.index() + length >= b.index())) {
                        length++;
                    }
                    clones.add(new Clone(a.file(), la.get(a.index()).number(), b.file(), lb.get(b.index()).number(), length));
                }
            }
        }
        clones.sort(Comparator.comparing(Clone::fileA).thenComparingInt(Clone::lineA)
                .thenComparing(Clone::fileB).thenComparingInt(Clone::lineB));
        return clones;
    }

    public static List<Smell> smells(List<Clone> clones) {
        List<Smell> smells = new ArrayList<>();
        for (Clone c : clones) {
            smells.add(new Smell("duplicated-code", c.fileA(), c.length() + " lines, also in " + c.fileB() + ":" + c.lineB()));
            smells.add(new Smell("duplicated-code", c.fileB(), c.length() + " lines, also in " + c.fileA() + ":" + c.lineA()));
        }
        return smells;
    }
}
