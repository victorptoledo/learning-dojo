package dojo;

import org.springframework.stereotype.Service;

@Service
public class LikeService {
    /** Adds the like. True when it is new. */
    public boolean add(String page, String user) {
        throw new UnsupportedOperationException("todo add");
    }

    /** Removes the like, if there is one. */
    public void remove(String page, String user) {
        throw new UnsupportedOperationException("todo remove");
    }

    public Likes of(String page) {
        throw new UnsupportedOperationException("todo of");
    }
}
