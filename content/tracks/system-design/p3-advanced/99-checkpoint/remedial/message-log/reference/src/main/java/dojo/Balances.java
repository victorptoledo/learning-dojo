package dojo;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Reads amounts from the log and books each one once. */
public class Balances {
    private static final int MOST = 10;

    private final MessageLog log;
    private final String group;
    private final Map<String, Long> balances = new HashMap<>();
    private final Map<Integer, Long> lastBooked = new HashMap<>();
    private final List<Message> broken = new ArrayList<>();

    public Balances(MessageLog log, String group) {
        this.log = log;
        this.group = group;
    }

    /** Books the next messages of a partition and returns how many. */
    public int run(int partition) {
        List<Message> messages = log.poll(group, partition, MOST);
        int booked = 0;
        for (Message message : messages) {
            if (message.offset() > lastBooked.getOrDefault(partition, -1L)) {
                booked += book(message) ? 1 : 0;
                lastBooked.put(partition, message.offset());
            }
        }
        if (!messages.isEmpty()) {
            log.commit(group, partition, messages.getLast().offset() + 1);
        }
        return booked;
    }

    private boolean book(Message message) {
        try {
            balances.merge(message.key(), Long.parseLong(message.body()), Long::sum);
            return true;
        } catch (NumberFormatException e) {
            broken.add(message);
            return false;
        }
    }

    public long of(String account) {
        return balances.getOrDefault(account, 0L);
    }

    public List<Message> broken() {
        return List.copyOf(broken);
    }
}
