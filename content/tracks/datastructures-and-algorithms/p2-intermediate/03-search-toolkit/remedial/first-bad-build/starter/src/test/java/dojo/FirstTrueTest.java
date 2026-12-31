package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class FirstTrueTest {
    @Test
    void build_42_broke_it() {
        assertEquals(42, FirstTrue.firstTrue(1, 100, build -> build >= 42));
        assertEquals(100, FirstTrue.firstTrue(1, 100, build -> false));
    }
}
