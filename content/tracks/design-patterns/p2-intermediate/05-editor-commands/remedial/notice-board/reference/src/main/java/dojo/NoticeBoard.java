package dojo;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/** Tells the members of a topic about each notice. */
public class NoticeBoard {
    /** A class and not a record: two subscriptions of the same member must be different. */
    private static final class Seat {
        final Consumer<String> member;

        Seat(Consumer<String> member) {
            this.member = member;
        }
    }

    private final Map<String, List<Seat>> topics = new HashMap<>();
    private final List<Exception> problems = new ArrayList<>();

    public Subscription subscribe(String topic, Consumer<String> member) {
        Seat seat = new Seat(member);
        List<Seat> seats = topics.computeIfAbsent(topic, t -> new ArrayList<>());
        seats.add(seat);
        return () -> seats.remove(seat);
    }

    /** Returns how many members got the notice. */
    public int publish(String topic, String notice) {
        int reached = 0;
        for (Seat seat : List.copyOf(topics.getOrDefault(topic, List.of()))) {
            try {
                seat.member.accept(notice);
                reached++;
            } catch (RuntimeException e) {
                problems.add(e);
            }
        }
        return reached;
    }

    public List<Exception> problems() {
        return List.copyOf(problems);
    }
}
