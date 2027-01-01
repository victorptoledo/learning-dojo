package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ExecutorTest {
    @Test
    void lists_book_titles() {
        var store = Library.store();
        var result = new Executor(store, 5).execute(List.of(Field.of("books", Map.of("first", 2), Field.of("title"))));
        assertEquals(
                Map.of("books", List.of(Map.of("title", "A Wizard of Earthsea"), Map.of("title", "The Left Hand of Darkness"))),
                result.data());
        assertEquals(List.of(), result.errors());
        assertEquals(List.of("books 2"), store.calls());
    }
}
