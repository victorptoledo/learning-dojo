package dojo.thumbs;

/**
 * The facade: one call that reads the source as the user, resizes it with the right resizer
 * and keeps the thumbnail, so callers never wire the proxies and the factory themselves.
 */
public final class Thumbnails {

    private final ImageStore store;
    private final ImageStore asUser;

    public Thumbnails(ImageStore store, User user) {
        this.store = new CachingImageStore(store, 64);
        this.asUser = new GuardedImageStore(this.store, user);
    }

    /** The key of the thumbnail of `key` whose longer side is at most `maxSize`. */
    public String thumbnail(String key, int maxSize) {
        Image source = asUser.load(key).orElseThrow(() -> new IllegalArgumentException("no image " + key));
        String thumbKey = "thumbs/" + maxSize + "/" + key;
        if (store.load(thumbKey).isPresent()) {
            return thumbKey;
        }
        store.save(thumbKey, Resizers.forFormat(source.format()).resize(source, maxSize));
        return thumbKey;
    }
}
