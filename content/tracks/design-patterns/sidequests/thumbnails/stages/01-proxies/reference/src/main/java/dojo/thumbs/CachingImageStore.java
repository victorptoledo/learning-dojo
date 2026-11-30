package dojo.thumbs;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** A caching proxy in front of a slow store: the last `capacity` images loaded or saved. */
public final class CachingImageStore implements ImageStore {

    private final ImageStore inner;
    private final Map<String, Image> cache;

    public CachingImageStore(ImageStore inner, int capacity) {
        if (capacity < 1) {
            throw new IllegalArgumentException("capacity must be at least 1");
        }
        this.inner = inner;
        this.cache = new LinkedHashMap<>(16, 0.75f, true) {
            @Override
            protected boolean removeEldestEntry(Map.Entry<String, Image> eldest) {
                return size() > capacity;
            }
        };
    }

    @Override
    public synchronized Optional<Image> load(String key) {
        Image cached = cache.get(key);
        if (cached != null) {
            return Optional.of(cached);
        }
        Optional<Image> loaded = inner.load(key);
        loaded.ifPresent(image -> cache.put(key, image));
        return loaded;
    }

    @Override
    public synchronized void save(String key, Image image) {
        inner.save(key, image);
        cache.put(key, image);
    }
}
