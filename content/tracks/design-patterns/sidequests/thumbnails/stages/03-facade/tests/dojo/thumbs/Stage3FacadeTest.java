package dojo.thumbs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage3FacadeTest {

    static final User ANA = new User("ana", true);

    @Test
    void aThumbnailIsResizedSavedAndNamedBySize() {
        var store = new CountingStore().with("private/dog", new Image("jpeg", 1024, 768));
        String key = new Thumbnails(store, ANA).thumbnail("private/dog", 300);
        assertEquals("thumbs/300/private/dog", key);
        assertEquals(new Image("jpeg", 300, 224), store.images.get(key));
    }

    @Test
    void anExistingThumbnailIsNotMadeAgain() {
        var store = new CountingStore().with("public/cat", new Image("png", 800, 600));
        var thumbnails = new Thumbnails(store, ANA);
        thumbnails.thumbnail("public/cat", 100);
        thumbnails.thumbnail("public/cat", 100);
        assertEquals(1, store.saves());
        assertEquals(1, store.loads("public/cat"), "the source is read once, then cached");
    }

    @Test
    void aThumbnailFromAnEarlierRunIsReused() {
        var store = new CountingStore().with("public/cat", new Image("png", 800, 600))
                .with("thumbs/100/public/cat", new Image("png", 100, 75));
        assertEquals("thumbs/100/public/cat", new Thumbnails(store, ANA).thumbnail("public/cat", 100));
        assertEquals(0, store.saves());
    }

    @Test
    void anonymousVisitorsGetThumbnailsOfPublicImages() {
        var store = new CountingStore().with("public/cat", new Image("webp", 400, 400));
        assertEquals("thumbs/64/public/cat", new Thumbnails(store, User.anonymous()).thumbnail("public/cat", 64));
        assertEquals(new Image("webp", 64, 64), store.images.get("thumbs/64/public/cat"));
    }

    @Test
    void privateImagesStayPrivateAndTheStoreIsUntouched() {
        var store = new CountingStore().with("private/dog", new Image("png", 100, 100));
        assertThrows(AccessDeniedException.class, () -> new Thumbnails(store, User.anonymous()).thumbnail("private/dog", 50));
        assertEquals(List.of(), store.calls);
    }

    @Test
    void aMissingImageIsNamed() {
        var error = assertThrows(IllegalArgumentException.class,
                () -> new Thumbnails(new CountingStore(), ANA).thumbnail("private/none", 50));
        assertEquals("no image private/none", error.getMessage());
    }

    @Test
    void anUnknownFormatSavesNothing() {
        var store = new CountingStore().with("public/anim", new Image("gif", 10, 10));
        assertThrows(IllegalArgumentException.class, () -> new Thumbnails(store, ANA).thumbnail("public/anim", 5));
        assertEquals(0, store.saves());
    }
}
