package dojo;

import java.net.URI;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.Function;

/** Walks through pages. */
public class Pages {
    public static List<String> all(String start, Function<String, Page> get, int most) {
        List<String> items = new ArrayList<>();
        Set<String> visited = new HashSet<>();
        String address = start;
        while (address != null) {
            if (visited.size() == most) {
                throw new IllegalStateException("more than " + most + " pages");
            }
            visited.add(address);
            Page page = get.apply(address);
            items.addAll(page.items());
            String next = LinkHeader.parse(page.link()).get("next");
            address = next == null ? null : URI.create(address).resolve(next).toString();
            if (visited.contains(address)) {
                throw new IllegalStateException("loop at " + address);
            }
        }
        return items;
    }
}
