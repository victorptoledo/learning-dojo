package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/**
 * Naive: the channels are strategies now, but the hub kept the duplicate suppression for
 * itself instead of decorating the channels. The structure tests must catch it.
 */
public class Notifier {
    private final Map<String, Channel> channels;
    private final Clock clock;
    private final Map<Message, Instant> lastSent = new HashMap<>();

    public Notifier(Map<String, Channel> channels) {
        this(channels, null);
    }

    private Notifier(Map<String, Channel> channels, Clock clock) {
        this.channels = Map.copyOf(channels);
        this.clock = clock;
    }

    public static Notifier standard(LegacySmsGateway operator, Mailer mailer, Clock clock) {
        return new Notifier(Map.of("sms", new SmsChannel(operator), "email", new EmailChannel(mailer)), clock);
    }

    public void send(Message message) {
        Channel channel = channels.get(message.channel());
        if (channel == null) {
            throw new IllegalArgumentException("unknown channel: " + message.channel());
        }
        if (clock != null) {
            Instant last = lastSent.get(message);
            if (last != null && Duration.between(last, clock.instant()).compareTo(Duration.ofMinutes(10)) < 0) {
                return;
            }
        }
        channel.deliver(message);
        if (clock != null) {
            lastSent.put(message, clock.instant());
        }
    }

    public Set<String> channels() {
        return new TreeSet<>(channels.keySet());
    }
}
