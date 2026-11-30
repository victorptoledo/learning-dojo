package dojo.thumbs;

import java.util.Optional;

/** A protection proxy: anonymous visitors read only public images, and only users save. */
public final class GuardedImageStore implements ImageStore {

    private final ImageStore inner;
    private final User user;

    public GuardedImageStore(ImageStore inner, User user) {
        this.inner = inner;
        this.user = user;
    }

    @Override
    public Optional<Image> load(String key) {
        if (!user.signedIn() && !key.startsWith("public/")) {
            throw new AccessDeniedException(user.name() + " may not load " + key);
        }
        return inner.load(key);
    }

    @Override
    public void save(String key, Image image) {
        if (!user.signedIn()) {
            throw new AccessDeniedException(user.name() + " may not save " + key);
        }
        inner.save(key, image);
    }
}
