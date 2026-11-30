package dojo.thumbs;

import java.util.Optional;

/** A caching proxy in front of a slow store. See README.md. */
public final class CachingImageStore implements ImageStore {

    public CachingImageStore(ImageStore inner, int capacity) {
    }

    @Override
    public Optional<Image> load(String key) {
        throw new UnsupportedOperationException("todo: write the caching proxy");
    }

    @Override
    public void save(String key, Image image) {
        throw new UnsupportedOperationException("todo: write the caching proxy");
    }
}
