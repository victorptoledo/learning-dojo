package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class CarouselTest {
    @Test
    void two_steps() {
        assertEquals(2, Carousel.turned("carousel", "rouselca"));
        assertEquals(-1, Carousel.turned("abc", "acb"));
    }
}
