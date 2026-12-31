package dojo;

import java.util.List;

/** Partitions with messages, and how far each group has read. */
public class MessageLog {
    public MessageLog(int partitions) {
        // todo
    }

    public Message append(String key, String body) {
        throw new UnsupportedOperationException("todo append");
    }

    public List<Message> poll(String group, int partition, int most) {
        throw new UnsupportedOperationException("todo poll");
    }

    public void commit(String group, int partition, long offset) {
        throw new UnsupportedOperationException("todo commit");
    }

    public long lag(String group) {
        throw new UnsupportedOperationException("todo lag");
    }
}
