package dojo;

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;
import java.util.stream.Stream;
import java.util.zip.CRC32;

/** Plans which scripts must run. */
public class Migrations {
    private static final Pattern NAME = Pattern.compile("V([0-9]+(?:\\.[0-9]+)*)__\\w+\\.sql");

    public record Plan(List<String> pending, List<String> problems) {}

    /** The numbers of a version, without zeros at the end. */
    private record Version(List<BigInteger> numbers) implements Comparable<Version> {
        static Version of(String text) {
            List<BigInteger> numbers = new ArrayList<>(Stream.of(text.split("\\.")).map(BigInteger::new).toList());
            while (numbers.size() > 1 && numbers.getLast().signum() == 0) {
                numbers.removeLast();
            }
            return new Version(numbers);
        }

        @Override
        public int compareTo(Version other) {
            for (int i = 0; i < Math.min(numbers.size(), other.numbers.size()); i++) {
                int order = numbers.get(i).compareTo(other.numbers.get(i));
                if (order != 0) {
                    return order;
                }
            }
            return Integer.compare(numbers.size(), other.numbers.size());
        }

        @Override
        public String toString() {
            return "version " + numbers.stream().map(BigInteger::toString).collect(Collectors.joining("."));
        }
    }

    public static long checksum(String text) {
        CRC32 crc = new CRC32();
        crc.update(text.replace("\r\n", "\n").getBytes(StandardCharsets.UTF_8));
        return crc.getValue();
    }

    public static Plan plan(Map<String, String> files, List<Applied> history) {
        List<String> problems = new ArrayList<>();
        TreeMap<Version, List<String>> byVersion = new TreeMap<>();
        for (String name : files.keySet()) {
            Matcher parts = NAME.matcher(name);
            if (parts.matches()) {
                byVersion.computeIfAbsent(Version.of(parts.group(1)), v -> new ArrayList<>()).add(name);
            } else {
                problems.add("bad name: " + name);
            }
        }
        TreeMap<Version, Long> ran = new TreeMap<>();
        history.forEach(applied -> ran.put(Version.of(applied.version()), applied.checksum()));

        List<String> pending = new ArrayList<>();
        byVersion.forEach((version, names) -> {
            if (names.size() > 1) {
                problems.add(version + " is there twice");
            } else if (ran.containsKey(version)) {
                if (checksum(files.get(names.getFirst())) != ran.get(version)) {
                    problems.add(version + " was changed after it ran");
                }
            } else if (!ran.isEmpty() && version.compareTo(ran.lastKey()) < 0) {
                problems.add(version + " comes too late");
            } else {
                pending.add(names.getFirst());
            }
        });
        ran.keySet().stream().filter(version -> !byVersion.containsKey(version)).forEach(version -> problems.add(version + " is missing"));
        return new Plan(problems.isEmpty() ? pending : List.of(), problems.stream().sorted().toList());
    }
}
