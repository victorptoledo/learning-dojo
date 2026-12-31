package dojo;

import java.util.List;
import java.util.function.Consumer;

/** Tells the members of a topic about each notice. */
public class NoticeBoard {
    public Subscription subscribe(String topic, Consumer<String> member) {
        throw new UnsupportedOperationException("todo subscribe");
    }

    /** Returns how many members got the notice. */
    public int publish(String topic, String notice) {
        throw new UnsupportedOperationException("todo publish");
    }

    public List<Exception> problems() {
        throw new UnsupportedOperationException("todo problems");
    }
}
