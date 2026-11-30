package dojo.thumbs;

import java.util.Optional;

/** A protection proxy: checks what the user may do before the store is touched. See README.md. */
public final class GuardedImageStore implements ImageStore {

    public GuardedImageStore(ImageStore inner, User user) {
    }

    @Override
    public Optional<Image> load(String key) {
        throw new UnsupportedOperationException("todo: write the guarded proxy");
    }

    @Override
    public void save(String key, Image image) {
        throw new UnsupportedOperationException("todo: write the guarded proxy");
    }
}
