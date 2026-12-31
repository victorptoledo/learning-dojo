package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.Random;
import java.util.function.Predicate;
import java.util.stream.IntStream;
import java.util.stream.Stream;

/** Looks for a small list that breaks a rule. */
public class Property {
    private static final int RUNS = 1_000;
    private static final int LONGEST = 20;
    private static final int LARGEST = 100;

    public static Optional<List<Integer>> counterexample(Predicate<List<Integer>> holds, long seed) {
        Random random = new Random(seed);
        for (int run = 0; run < RUNS; run++) {
            List<Integer> list = random.ints(random.nextInt(LONGEST + 1), -LARGEST, LARGEST + 1).boxed().toList();
            if (isBad(list, holds)) {
                return Optional.of(shrink(list, holds));
            }
        }
        return Optional.empty();
    }

    private static boolean isBad(List<Integer> list, Predicate<List<Integer>> holds) {
        try {
            return !holds.test(new ArrayList<>(list));
        } catch (RuntimeException e) {
            return true;
        }
    }

    public static List<Integer> shrink(List<Integer> bad, Predicate<List<Integer>> holds) {
        List<Integer> smallest = List.copyOf(bad);
        while (true) {
            Optional<List<Integer>> smaller = steps(smallest).filter(list -> isBad(list, holds)).findFirst();
            if (smaller.isEmpty()) {
                return smallest;
            }
            smallest = smaller.get();
        }
    }

    private static Stream<List<Integer>> steps(List<Integer> list) {
        Stream<List<Integer>> shorter = IntStream.range(0, list.size()).mapToObj(place -> without(list, place));
        Stream<List<Integer>> closer = IntStream.range(0, list.size()).boxed()
                .flatMap(place -> closerToZero(list.get(place)).map(number -> with(list, place, number)));
        return Stream.concat(shorter, closer);
    }

    private static Stream<Integer> closerToZero(int number) {
        return number == 0 ? Stream.empty() : Stream.of(0, number / 2, number - Integer.signum(number));
    }

    private static List<Integer> without(List<Integer> list, int place) {
        List<Integer> copy = new ArrayList<>(list);
        copy.remove(place);
        return copy;
    }

    private static List<Integer> with(List<Integer> list, int place, int number) {
        List<Integer> copy = new ArrayList<>(list);
        copy.set(place, number);
        return copy;
    }
}
