package dojo.thumbs;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** A fake store that keeps images in a map and records every call. */
final class CountingStore implements ImageStore {

    final Map<String, Image> images = new HashMap<>();
    final List<String> calls = new ArrayList<>();

    CountingStore with(String key, Image image) {
        images.put(key, image);
        return this;
    }

    long loads(String key) {
        return calls.stream().filter(call -> call.equals("load " + key)).count();
    }

    long saves() {
        return calls.stream().filter(call -> call.startsWith("save ")).count();
    }

    @Override
    public Optional<Image> load(String key) {
        calls.add("load " + key);
        return Optional.ofNullable(images.get(key));
    }

    @Override
    public void save(String key, Image image) {
        calls.add("save " + key);
        images.put(key, image);
    }
}
