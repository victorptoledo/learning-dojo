package dojo;

import java.util.Comparator;
import java.util.NoSuchElementException;
import java.util.PriorityQueue;

/** The median of all numbers so far. */
public class RunningMedian {
    private final PriorityQueue<Integer> low = new PriorityQueue<>(Comparator.reverseOrder());
    private final PriorityQueue<Integer> high = new PriorityQueue<>();

    public void add(int value) {
        low.add(value);
        high.add(low.poll());
        if (high.size() > low.size()) {
            low.add(high.poll());
        }
    }

    public double median() {
        if (low.isEmpty()) {
            throw new NoSuchElementException("no numbers yet");
        }
        return low.size() > high.size() ? low.peek() : ((double) low.peek() + high.peek()) / 2;
    }

    public int size() {
        return low.size() + high.size();
    }
}
