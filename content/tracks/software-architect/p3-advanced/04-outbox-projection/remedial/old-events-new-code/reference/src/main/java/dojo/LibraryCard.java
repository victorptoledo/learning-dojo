package dojo;

import java.util.List;
import java.util.Map;
import java.util.TreeSet;

/** Builds a card from its events. */
public class LibraryCard {
    public static Upcasters upcasters() {
        return new Upcasters()
                .add("CardOpened", 1, LibraryCard::splitName)
                .add("BookReturned", 1, data -> {
                    data.put("fee", "0");
                    return data;
                })
                .add("BookReturned", 2, data -> {
                    data.put("feeCents", Long.toString(Long.parseLong(data.remove("fee")) * 100));
                    return data;
                });
    }

    private static Map<String, String> splitName(Map<String, String> data) {
        String name = data.remove("name");
        int space = name.lastIndexOf(' ');
        data.put("firstName", space < 0 ? "" : name.substring(0, space));
        data.put("lastName", name.substring(space + 1));
        return data;
    }

    public static Card replay(List<Raw> events, Upcasters upcasters) {
        String name = "";
        TreeSet<String> borrowed = new TreeSet<>();
        long fee = 0;
        for (Raw old : events) {
            Raw event = upcasters.upcast(old);
            Map<String, String> data = event.data();
            switch (event.type()) {
                case "CardOpened" -> name = (data.get("firstName") + " " + data.get("lastName")).strip();
                case "BookBorrowed" -> borrowed.add(data.get("title"));
                case "BookReturned" -> {
                    borrowed.remove(data.get("title"));
                    fee += Long.parseLong(data.get("feeCents"));
                }
                default -> { }
            }
        }
        return new Card(name, borrowed, fee, events.size());
    }
}
