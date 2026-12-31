package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class DialCodesTest {
    @Test
    void the_longest_code_wins() {
        var codes = new DialCodes();
        codes.add("55", "Brazil");
        codes.add("5521", "Rio de Janeiro");
        assertEquals("Rio de Janeiro", codes.placeOf("5521987654321"));
        assertEquals("Brazil", codes.placeOf("5511987654321"));
    }
}
