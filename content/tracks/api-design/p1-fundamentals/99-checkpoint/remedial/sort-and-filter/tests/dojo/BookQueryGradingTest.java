package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.BookQuery.Sort;
import java.util.List;
import org.junit.jupiter.api.Test;

class BookQueryGradingTest {
    static void mistakes(String query, String... expected) {
        assertEquals(List.of(expected), assertThrows(BadQuery.class, () -> BookQuery.parse(query), query).mistakes);
    }

    @Test
    void without_wishes() {
        var all = new BookQuery(List.of(), List.of(new Sort("title", false), new Sort("id", false)), List.of("id", "title", "year", "price", "genre"));
        assertEquals(all, BookQuery.parse(null));
        assertEquals(all, BookQuery.parse(""));
    }

    @Test
    void lists_keep_their_order() {
        var query = BookQuery.parse("fields=year,id&sort=price,-title&genre=sf,crime");
        assertEquals(List.of("year", "id"), query.fields());
        assertEquals(List.of(new Sort("price", false), new Sort("title", true), new Sort("id", false)), query.sort());
        assertEquals(List.of("sf", "crime"), query.genres());
    }

    @Test
    void decoding_comes_last() {
        assertEquals(List.of("science fiction", "rock, pop", "a&b=c", "müll"),
                BookQuery.parse("genre=science+fiction,rock%2C+pop,a%26b%3Dc,m%C3%BCll").genres());
    }

    @Test
    void only_what_is_on_the_list() {
        mistakes("sort=secret", "cannot sort by secret");
        mistakes("sort=-id", "cannot sort by id");
        mistakes("sort=Title", "cannot sort by Title");
        mistakes("fields=title,password", "unknown field: password");
        mistakes("sort=title%3BDROP+TABLE", "cannot sort by title;DROP TABLE");
    }

    @Test
    void all_mistakes_at_once() {
        mistakes("colour=red&sort=year,-year,x&genre=&fields=id,,id&sort=title",
                "unknown parameter: colour", "sort has year twice", "cannot sort by x", "genre has an empty value",
                "fields has an empty value", "fields has id twice", "sort is there twice");
        mistakes("genre", "genre has an empty value");
        mistakes("genre=a&", "unknown parameter: ");
    }
}
