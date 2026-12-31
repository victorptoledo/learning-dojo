package dojo;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.IntStream;
import java.util.stream.Stream;

/** Partitions with messages, and how far each group has read. */
public class MessageLog {
    private record Place(String group, int partition) {}

    private final List<List<Message>> partitions;
    private final Map<Place, Long> committed = new HashMap<>();

    public MessageLog(int partitions) {
        this.partitions = Stream.<List<Message>>generate(ArrayList::new).limit(partitions).toList();
    }

    public Message append(String key, String body) {
        int partition = Math.floorMod(key.hashCode(), partitions.size());
        List<Message> messages = partitions.get(partition);
        Message message = new Message(partition, messages.size(), key, body);
        messages.add(message);
        return message;
    }

    private long offset(String group, int partition) {
        return committed.getOrDefault(new Place(group, partition), 0L);
    }

    public List<Message> poll(String group, int partition, int most) {
        return partitions.get(partition).stream().skip(offset(group, partition)).limit(most).toList();
    }

    public void commit(String group, int partition, long offset) {
        if (offset < 0 || offset > partitions.get(partition).size()) {
            throw new IllegalArgumentException("offset " + offset);
        }
        committed.put(new Place(group, partition), offset);
    }

    public long lag(String group) {
        return IntStream.range(0, partitions.size()).mapToLong(p -> partitions.get(p).size() - offset(group, p)).sum();
    }
}
