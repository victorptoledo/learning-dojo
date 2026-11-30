package dojo.thumbs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class Stage1ProxiesTest {

    static final Image CAT = new Image("png", 800, 600);
    static final Image DOG = new Image("jpeg", 1024, 768);
    static final User ANA = new User("ana", true);

    @Test
    void aSecondLoadIsServedFromTheCache() {
        var store = new CountingStore().with("cat", CAT);
        var cache = new CachingImageStore(store, 2);
        assertEquals(Optional.of(CAT), cache.load("cat"));
        assertEquals(Optional.of(CAT), cache.load("cat"));
        assertEquals(1, store.loads("cat"));
    }

    @Test
    void missesAreNotCached() {
        var store = new CountingStore();
        var cache = new CachingImageStore(store, 2);
        assertEquals(Optional.empty(), cache.load("ghost"));
        store.with("ghost", CAT);
        assertEquals(Optional.of(CAT), cache.load("ghost"));
        assertEquals(2, store.loads("ghost"));
    }

    @Test
    void saveWritesThroughAndIsCached() {
        var store = new CountingStore();
        var cache = new CachingImageStore(store, 2);
        cache.save("dog", DOG);
        assertEquals(DOG, store.images.get("dog"));
        assertEquals(Optional.of(DOG), cache.load("dog"));
        assertEquals(0, store.loads("dog"));
    }

    @Test
    void theLeastRecentlyUsedImageIsEvicted() {
        var store = new CountingStore().with("a", CAT).with("b", DOG).with("c", CAT);
        var cache = new CachingImageStore(store, 2);
        cache.load("a");
        cache.load("b");
        cache.load("a");
        cache.load("c");
        cache.load("a");
        cache.load("b");
        assertEquals(1, store.loads("a"), "a was used recently and stayed");
        assertEquals(2, store.loads("b"), "b was the least recently used when c came in");
        assertEquals(1, store.loads("c"));
    }

    @Test
    void aCapacityBelowOneIsRefused() {
        assertThrows(IllegalArgumentException.class, () -> new CachingImageStore(new CountingStore(), 0));
    }

    @Test
    void anonymousVisitorsReadOnlyPublicImages() {
        var store = new CountingStore().with("public/cat", CAT).with("private/dog", DOG);
        var guarded = new GuardedImageStore(store, User.anonymous());
        assertEquals(Optional.of(CAT), guarded.load("public/cat"));
        var denied = assertThrows(AccessDeniedException.class, () -> guarded.load("private/dog"));
        assertEquals("anonymous may not load private/dog", denied.getMessage());
        assertEquals(0, store.loads("private/dog"), "the store is never asked");
    }

    @Test
    void onlySignedInUsersSave() {
        var store = new CountingStore();
        var denied = assertThrows(AccessDeniedException.class,
                () -> new GuardedImageStore(store, User.anonymous()).save("public/x", CAT));
        assertEquals("anonymous may not save public/x", denied.getMessage());
        assertEquals(List.of(), store.calls);
        new GuardedImageStore(store, ANA).save("private/x", CAT);
        assertEquals(CAT, store.images.get("private/x"));
    }

    @Test
    void signedInUsersReadEverything() {
        var store = new CountingStore().with("private/dog", DOG);
        assertEquals(Optional.of(DOG), new GuardedImageStore(store, ANA).load("private/dog"));
    }

    @Test
    void theProxiesStack() {
        var store = new CountingStore().with("public/cat", CAT);
        ImageStore stack = new GuardedImageStore(new CachingImageStore(store, 4), User.anonymous());
        stack.load("public/cat");
        stack.load("public/cat");
        assertEquals(1, store.loads("public/cat"));
        assertThrows(AccessDeniedException.class, () -> stack.load("private/cat"));
    }
}
