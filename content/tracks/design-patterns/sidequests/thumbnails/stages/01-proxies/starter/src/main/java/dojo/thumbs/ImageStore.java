package dojo.thumbs;

import java.util.Optional;

/** Where images live. The real one is slow and remote; the tests pass fakes that count calls. */
public interface ImageStore {

    Optional<Image> load(String key);

    void save(String key, Image image);
}
