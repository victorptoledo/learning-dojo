package dojo;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentSkipListSet;
import org.springframework.stereotype.Service;

@Service
public class LikeService {
    private final Map<String, Set<String>> likes = new ConcurrentHashMap<>();

    /** Adds the like. True when it is new. */
    public boolean add(String page, String user) {
        return likes.computeIfAbsent(page, p -> new ConcurrentSkipListSet<>()).add(user);
    }

    /** Removes the like, if there is one. */
    public void remove(String page, String user) {
        Set<String> users = likes.get(page);
        if (users != null) {
            users.remove(user);
        }
    }

    public Likes of(String page) {
        List<String> users = List.copyOf(likes.getOrDefault(page, Set.of()));
        return new Likes(page, users.size(), users);
    }
}
