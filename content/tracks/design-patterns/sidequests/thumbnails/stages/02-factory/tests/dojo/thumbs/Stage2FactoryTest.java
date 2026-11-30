package dojo.thumbs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

class Stage2FactoryTest {

    @Test
    void theLongerSideFitsAndTheShapeStays() {
        assertEquals(new Image("png", 200, 150), Resizers.forFormat("png").resize(new Image("png", 800, 600), 200));
        assertEquals(new Image("png", 75, 200), Resizers.forFormat("png").resize(new Image("png", 300, 800), 200));
    }

    @Test
    void sizesRoundDownAndNeverReachZero() {
        assertEquals(new Image("png", 100, 33), Resizers.forFormat("png").resize(new Image("png", 300, 100), 100));
        assertEquals(new Image("png", 10, 1), Resizers.forFormat("png").resize(new Image("png", 1000, 10), 10));
    }

    @Test
    void imagesAreNeverEnlarged() {
        assertEquals(new Image("png", 120, 80), Resizers.forFormat("png").resize(new Image("png", 120, 80), 500));
    }

    @Test
    void jpegSidesAreEven() {
        assertEquals(new Image("jpeg", 200, 66), Resizers.forFormat("jpeg").resize(new Image("jpeg", 300, 100), 200));
        assertEquals(new Image("jpeg", 2, 2), Resizers.forFormat("jpeg").resize(new Image("jpeg", 1000, 1), 3));
    }

    @Test
    void webpRefusesSizesItCannotEncode() {
        assertEquals(new Image("webp", 100, 50), Resizers.forFormat("webp").resize(new Image("webp", 400, 200), 100));
        assertThrows(IllegalArgumentException.class,
                () -> Resizers.forFormat("webp").resize(new Image("webp", 40000, 20000), 20000));
    }

    @Test
    void formatsIgnoreCaseAndJpgIsJpeg() {
        assertSame(Resizers.forFormat("jpeg"), Resizers.forFormat("JPG"));
        assertSame(Resizers.forFormat("png"), Resizers.forFormat("PNG"));
    }

    @Test
    void oneSharedInstancePerFormat() {
        assertSame(Resizers.forFormat("webp"), Resizers.forFormat("webp"));
    }

    @Test
    void unknownFormatsAreRefusedByName() {
        var error = assertThrows(IllegalArgumentException.class, () -> Resizers.forFormat("gif"));
        assertEquals("no resizer for gif", error.getMessage());
    }

    @Test
    void aSizeBelowOneIsRefused() {
        assertThrows(IllegalArgumentException.class, () -> Resizers.forFormat("png").resize(new Image("png", 10, 10), 0));
    }

    @Test
    void anyLambdaCanBeAResizer() {
        Resizer same = (image, maxSize) -> image;
        assertEquals(new Image("png", 1, 1), same.resize(new Image("png", 1, 1), 5));
    }
}
