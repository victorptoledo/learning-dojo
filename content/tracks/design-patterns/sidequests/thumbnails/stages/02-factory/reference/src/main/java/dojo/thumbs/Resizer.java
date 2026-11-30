package dojo.thumbs;

/** Shrinks an image so its longer side fits in `maxSize`, the way its format needs. */
public interface Resizer {

    Image resize(Image image, int maxSize);
}
