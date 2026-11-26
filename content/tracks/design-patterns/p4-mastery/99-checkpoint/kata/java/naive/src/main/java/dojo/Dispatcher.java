package dojo;

import java.util.ArrayList;
import java.util.List;

/** Works, but keeps the held messages and their channels in two parallel lists. */
public final class Dispatcher {
    private static final int QUIET_FROM = 22;
    private static final int QUIET_UNTIL = 7;

    private final List<String> sent = new ArrayList<>();
    private final List<String> held = new ArrayList<>();
    private final List<Channel> heldChannels = new ArrayList<>();
    private long costCents;

    /** Sends now, or holds an SMS or push during quiet hours. Returns whether it was sent. */
    public boolean send(String channelName, String user, String text, int hour) {
        Channel channel = Channel.parse(channelName);
        if (text == null || text.isBlank()) {
            throw new IllegalArgumentException("text is required");
        }
        checkHour(hour);
        String message = channel.format(user, text);
        if (channel.waitsForQuietHours() && isQuiet(hour)) {
            held.add(message);
            heldChannels.add(channel);
            return false;
        }
        deliver(channel, message);
        return true;
    }

    /** Outside quiet hours, sends everything held, in order. Returns how many were sent. */
    public int releaseHeld(int hour) {
        checkHour(hour);
        if (isQuiet(hour)) {
            return 0;
        }
        int released = held.size();
        for (int i = 0; i < released; i++) {
            deliver(heldChannels.get(i), held.get(i));
        }
        held.clear();
        heldChannels.clear();
        return released;
    }

    public List<String> sent() {
        return List.copyOf(sent);
    }

    public List<String> held() {
        return List.copyOf(held);
    }

    public long costCents() {
        return costCents;
    }

    private void deliver(Channel channel, String message) {
        sent.add(message);
        costCents += channel.costCents();
    }

    private static boolean isQuiet(int hour) {
        return hour >= QUIET_FROM || hour < QUIET_UNTIL;
    }

    private static void checkHour(int hour) {
        if (hour < 0 || hour > 23) {
            throw new IllegalArgumentException("hour must be 0-23");
        }
    }
}
