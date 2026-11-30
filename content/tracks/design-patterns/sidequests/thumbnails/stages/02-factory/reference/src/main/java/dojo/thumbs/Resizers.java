package dojo.thumbs;

import java.util.Locale;
import java.util.Map;

/** The factory of resizers: one shared instance per format. */
public final class Resizers {

    private static final Resizer PNG = (image, maxSize) -> fit(image, maxSize, false);
    private static final Resizer JPEG = (image, maxSize) -> fit(image, maxSize, true);
    private static final Resizer WEBP = (image, maxSize) -> {
        if (maxSize > 16383) {
            throw new IllegalArgumentException("webp images are at most 16383 pixels wide");
        }
        return fit(image, maxSize, false);
    };
    private static final Map<String, Resizer> BY_FORMAT = Map.of("png", PNG, "jpeg", JPEG, "jpg", JPEG, "webp", WEBP);

    private Resizers() {
    }

    public static Resizer forFormat(String format) {
        Resizer resizer = BY_FORMAT.get(format.toLowerCase(Locale.ROOT));
        if (resizer == null) {
            throw new IllegalArgumentException("no resizer for " + format);
        }
        return resizer;
    }

    private static Image fit(Image image, int maxSize, boolean even) {
        if (maxSize < 1) {
            throw new IllegalArgumentException("maxSize must be at least 1");
        }
        int longer = Math.max(image.width(), image.height());
        int width = image.width();
        int height = image.height();
        if (longer > maxSize) {
            // Integer arithmetic: 300 * 100 / 300 is exactly 100, where doubles give 99.999...
            width = Math.max(1, (int) ((long) width * maxSize / longer));
            height = Math.max(1, (int) ((long) height * maxSize / longer));
        }
        if (even) {
            width = Math.max(2, width - width % 2);
            height = Math.max(2, height - height % 2);
        }
        return new Image(image.format(), width, height);
    }
}
