package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class RecordCardGradingTest {
    private record Book(String title, List<String> authors, @Hidden String shelf, @Label("In stock") boolean stock) {}

    record Sizes(@Unit("mm") Integer width, @Unit("s") Long time, @Label("Mass") @Unit("kg") double mass) {}

    record Nothing() {}

    record Secret(@Hidden String code) {}

    record Wrong(int ok, @Unit("km") String city) {}

    record WrongButHidden(@Hidden @Unit("km") String city) {}

    record Fragile(String name) {
        @Override
        public String name() {
            throw new ArithmeticException("broken accessor");
        }
    }

    @Test
    void components_are_in_declaration_order_and_some_hidden() {
        assertEquals("title: Emma\nauthors: [Austen]\nIn stock: true",
                RecordCard.print(new Book("Emma", List.of("Austen"), "B7", true)));
    }

    @Test
    void units_follow_every_kind_of_number() {
        assertEquals("width: 5 mm\ntime: 60 s\nMass: 1.5 kg", RecordCard.print(new Sizes(5, 60L, 1.5)));
    }

    @Test
    void null_is_a_dash_without_a_unit() {
        assertEquals("width: -\ntime: -\nMass: 0.0 kg", RecordCard.print(new Sizes(null, null, 0)));
        assertEquals("title: -\nauthors: -\nIn stock: false", RecordCard.print(new Book(null, null, null, false)));
    }

    @Test
    void nothing_to_print() {
        assertEquals("", RecordCard.print(new Nothing()));
        assertEquals("", RecordCard.print(new Secret("1234")));
    }

    @Test
    void a_unit_on_text_is_a_programming_error() {
        for (Object bad : List.of(new Wrong(1, "Porto"), new Wrong(1, null))) {
            var e = assertThrows(IllegalStateException.class, () -> RecordCard.print(bad));
            assertEquals("Wrong.city", e.getMessage());
        }
        var e = assertThrows(IllegalStateException.class, () -> RecordCard.print(new WrongButHidden(null)));
        assertEquals("WrongButHidden.city", e.getMessage());
    }

    @Test
    void an_accessor_throws_its_own_exception() {
        var e = assertThrows(ArithmeticException.class, () -> RecordCard.print(new Fragile("x")));
        assertEquals("broken accessor", e.getMessage());
    }

    @Test
    void only_records_are_accepted() {
        assertThrows(IllegalArgumentException.class, () -> RecordCard.print(null));
        assertThrows(IllegalArgumentException.class, () -> RecordCard.print("text"));
    }
}
