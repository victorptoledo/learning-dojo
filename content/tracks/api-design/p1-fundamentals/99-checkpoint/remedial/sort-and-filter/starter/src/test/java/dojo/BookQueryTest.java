package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.BookQuery.Sort;
import java.util.List;
import org.junit.jupiter.api.Test;

class BookQueryTest {
    @Test
    void the_newest_crime_novels() {
        var query = BookQuery.parse("genre=crime&sort=-year&fields=title");
        assertEquals(new BookQuery(List.of("crime"), List.of(new Sort("year", true), new Sort("id", false)), List.of("title")), query);
    }
}
