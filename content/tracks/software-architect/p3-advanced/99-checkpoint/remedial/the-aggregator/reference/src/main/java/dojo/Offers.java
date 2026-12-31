package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.Consumer;

/** Makes one answer from many messages. */
public class Offers {
    private record Open(Set<String> shops, Instant until, TreeMap<String, Long> prices) {}

    private record Early(Instant until, Map<String, Long> prices) {}

    private final Duration patience;
    private final Clock clock;
    private final Consumer<Best> out;
    private final Map<String, Open> open = new LinkedHashMap<>();
    private final Map<String, Early> early = new HashMap<>();
    private final Set<String> over = new HashSet<>();

    public Offers(Duration patience, Clock clock, Consumer<Best> out) {
        this.patience = patience;
        this.clock = clock;
        this.out = out;
    }

    public void ask(String request, Set<String> shops) {
        if (over.contains(request) || open.containsKey(request)) {
            return;
        }
        open.put(request, new Open(Set.copyOf(shops), clock.instant().plus(patience), new TreeMap<>()));
        Early kept = early.remove(request);
        if (kept != null) {
            kept.prices().keySet().retainAll(shops);
            open.get(request).prices().putAll(kept.prices());
        }
        endWhenComplete(request);
    }

    public void answer(String request, String shop, long cents) {
        if (over.contains(request)) {
            return;
        }
        Open asked = open.get(request);
        if (asked == null) {
            early.computeIfAbsent(request, r -> new Early(clock.instant().plus(patience), new HashMap<>())).prices().putIfAbsent(shop, cents);
        } else if (asked.shops().contains(shop)) {
            asked.prices().putIfAbsent(shop, cents);
            endWhenComplete(request);
        }
    }

    private void endWhenComplete(String request) {
        Open asked = open.get(request);
        if (asked.prices().size() == asked.shops().size()) {
            end(request);
        }
    }

    private void end(String request) {
        Open asked = open.remove(request);
        over.add(request);
        String shop = null;
        long cents = -1;
        // The shops are sorted, so the first one with the best price wins.
        for (var price : asked.prices().entrySet()) {
            if (price.getValue() >= 0 && (shop == null || price.getValue() < cents)) {
                shop = price.getKey();
                cents = price.getValue();
            }
        }
        out.accept(new Best(request, shop, cents, asked.prices().size(), asked.shops().size()));
    }

    public void tick() {
        Instant now = clock.instant();
        early.values().removeIf(answers -> !now.isBefore(answers.until()));
        List<String> ended = open.entrySet().stream().filter(entry -> !now.isBefore(entry.getValue().until())).map(Map.Entry::getKey).toList();
        ended.forEach(this::end);
    }

    public int waiting() {
        return open.size();
    }
}
