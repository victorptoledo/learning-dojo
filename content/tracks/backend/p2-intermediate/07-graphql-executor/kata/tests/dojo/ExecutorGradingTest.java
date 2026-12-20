package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ExecutorGradingTest {
    private final InMemoryStore store = Library.store();

    private Result run(int maxDepth, Field... query) {
        return new Executor(store, maxDepth).execute(List.of(query));
    }

    private Result run(Field... query) {
        return run(10, query);
    }

    private static Map<String, Object> obj(Object... keysAndValues) {
        var map = new HashMap<String, Object>();
        for (int i = 0; i < keysAndValues.length; i += 2) {
            map.put((String) keysAndValues[i], keysAndValues[i + 1]);
        }
        return map;
    }

    private static List<Object> list(Object... items) {
        return new ArrayList<>(Arrays.asList(items));
    }

    private static GraphQLError error(String message, String... path) {
        return new GraphQLError(message, List.of(path));
    }

    // ---- fields, arguments and aliases ----------------------------------------------------

    @Test
    void books_default_to_the_first_ten() {
        var result = run(Field.of("books", Field.of("title"), Field.of("year")));
        assertEquals(5, ((List<?>) result.data().get("books")).size());
        assertEquals(obj("title", "Solaris", "year", 1961), ((List<?>) result.data().get("books")).get(2));
        assertEquals(List.of("books 10"), store.calls());
    }

    @Test
    void ids_are_strings_and_keys_follow_the_selection() {
        var result = run(Field.of("books", Map.of("first", 1), Field.of("year"), Field.of("id"), Field.of("title")));
        var book = (Map<?, ?>) ((List<?>) result.data().get("books")).getFirst();
        assertEquals(obj("year", 1968, "id", "10", "title", "A Wizard of Earthsea"), book);
        assertEquals(List.of("year", "id", "title"), List.copyOf(book.keySet()));
    }

    @Test
    void aliases_rename_the_keys() {
        var result = run(Field.of("books", Map.of("first", 1), Field.of("title").as("name")).as("top"));
        assertEquals(obj("top", list(obj("name", "A Wizard of Earthsea"))), result.data());
    }

    @Test
    void root_fields_run_in_order() {
        var result = run(
                Field.of("author", Map.of("id", "2"), Field.of("name")),
                Field.of("books", Map.of("first", 1), Field.of("id")));
        assertEquals(List.of("author", "books"), List.copyOf(result.data().keySet()));
        assertEquals(List.of("authorsByIds [2]", "books 1"), store.calls());
    }

    // ---- batching ---------------------------------------------------------------------

    @Test
    void authors_of_a_list_load_in_one_call() {
        var result = run(Field.of("books", Field.of("title"), Field.of("author", Field.of("name"))));
        var books = (List<?>) result.data().get("books");
        assertEquals(obj("title", "Solaris", "author", obj("name", "Stanisław Lem")), books.get(2));
        assertEquals(List.of("books 10", "authorsByIds [1, 2, 9]"), store.calls());
    }

    @Test
    void a_missing_author_is_null_without_an_error() {
        var result = run(Field.of("books", Field.of("title"), Field.of("author", Field.of("name"))));
        assertEquals(obj("title", "A Lost Book", "author", null), ((List<?>) result.data().get("books")).get(4));
        assertEquals(List.of(), result.errors());
    }

    @Test
    void every_level_is_one_call() {
        var result = run(Field.of("books", Map.of("first", 3),
                Field.of("author", Field.of("books", Field.of("title"), Field.of("author", Field.of("country"))))));
        var books = (List<?>) result.data().get("books");
        assertEquals(
                obj("author", obj("books", list(
                        obj("title", "Solaris", "author", obj("country", "PL")),
                        obj("title", "The Cyberiad", "author", obj("country", "PL"))))),
                books.get(2));
        assertEquals(List.of("books 3", "authorsByIds [1, 2]", "booksByAuthorIds [1, 2]", "authorsByIds [1, 2]"),
                store.calls());
    }

    @Test
    void an_empty_level_makes_no_call() {
        var empty = new InMemoryStore(List.of(), List.of());
        var result = new Executor(empty, 5).execute(List.of(Field.of("books", Field.of("author", Field.of("name")))));
        assertEquals(obj("books", list()), result.data());
        assertEquals(List.of("books 10"), empty.calls());
    }

    // ---- single objects ---------------------------------------------------------------

    @Test
    void a_book_by_id_with_its_author() {
        var result = run(Field.of("book", Map.of("id", "12"), Field.of("title"),
                Field.of("author", Field.of("name"), Field.of("country"))));
        assertEquals(obj("book", obj("title", "Solaris", "author", obj("name", "Stanisław Lem", "country", "PL"))),
                result.data());
        assertEquals(List.of("booksByIds [12]", "authorsByIds [2]"), store.calls());
    }

    @Test
    void an_unknown_id_is_null() {
        var result = run(Field.of("book", Map.of("id", "99"), Field.of("title")));
        assertEquals(obj("book", null), result.data());
        assertEquals(List.of(), result.errors());
    }

    @Test
    void an_id_that_is_not_a_number_finds_nothing_without_a_call() {
        var result = run(Field.of("author", Map.of("id", "lem"), Field.of("name")));
        assertEquals(obj("author", null), result.data());
        assertEquals(List.of(), store.calls());
    }

    @Test
    void an_author_with_no_books_and_no_country() {
        var result = run(Field.of("author", Map.of("id", "3"), Field.of("name"), Field.of("country"),
                Field.of("books", Field.of("title"))));
        assertEquals(obj("author", obj("name", "Anonymous", "country", null, "books", list())), result.data());
    }

    // ---- field errors -----------------------------------------------------------------

    @Test
    void first_out_of_range_is_a_field_error() {
        for (int first : new int[] {0, 51}) {
            var result = new Executor(store, 5).execute(List.of(
                    Field.of("books", Map.of("first", first), Field.of("title")).as("page"),
                    Field.of("book", Map.of("id", "10"), Field.of("title"))));
            assertEquals(obj("page", null, "book", obj("title", "A Wizard of Earthsea")), result.data());
            assertEquals(List.of(error("Argument \"first\" must be between 1 and 50.", "page")), result.errors());
        }
        assertEquals(List.of("booksByIds [10]", "booksByIds [10]"), store.calls());
    }

    @Test
    void first_at_the_limits_is_fine() {
        assertEquals(List.of(), run(Field.of("books", Map.of("first", 50), Field.of("id"))).errors());
        assertEquals(List.of(), run(Field.of("books", Map.of("first", 1), Field.of("id"))).errors());
    }

    // ---- validation -------------------------------------------------------------------

    @Test
    void an_unknown_field_rejects_the_whole_query() {
        var result = run(
                Field.of("books", Field.of("title")),
                Field.of("books", Field.of("author", Field.of("age"))).as("more"));
        assertNull(result.data());
        assertEquals(List.of(error("Cannot query field \"age\" on type \"Author\".", "more", "author", "age")),
                result.errors());
        assertEquals(List.of(), store.calls());
    }

    @Test
    void an_unknown_root_field() {
        assertEquals(List.of(error("Cannot query field \"publishers\" on type \"Query\".", "publishers")),
                run(Field.of("publishers", Field.of("name"))).errors());
    }

    @Test
    void objects_need_a_selection_and_scalars_must_not_have_one() {
        var result = run(Field.of("books", Field.of("author"), Field.of("title", Field.of("length"))));
        assertNull(result.data());
        assertEquals(List.of(
                error("Field \"author\" of type \"Author\" must have a selection of subfields.", "books", "author"),
                error("Field \"title\" must not have a selection since type \"String\" has no subfields.",
                        "books", "title")),
                result.errors());
    }

    @Test
    void arguments_are_checked() {
        var result = run(
                Field.of("book", Field.of("title")),
                Field.of("books", Map.of("limit", 5), Field.of("title")));
        assertNull(result.data());
        assertEquals(List.of(
                error("Field \"book\" argument \"id\" is required.", "book"),
                error("Unknown argument \"limit\" on field \"Query.books\".", "books")),
                result.errors());
    }

    @Test
    void a_query_deeper_than_the_limit_is_rejected() {
        var query = Field.of("books", Field.of("author", Field.of("books", Field.of("title"))));
        var result = run(3, query);
        assertNull(result.data());
        assertEquals(List.of(error("Query depth 4 exceeds the maximum of 3.")), result.errors());
        assertEquals(List.of(), store.calls());
        assertEquals(List.of(), run(4, query).errors());
    }

    @Test
    void every_problem_is_reported_with_the_depth_last() {
        var result = run(2,
                Field.of("books", Field.of("author", Field.of("books", Field.of("pages")))),
                Field.of("book", Field.of("id")));
        assertEquals(List.of(
                error("Cannot query field \"pages\" on type \"Book\".", "books", "author", "books", "pages"),
                error("Field \"book\" argument \"id\" is required.", "book"),
                error("Query depth 4 exceeds the maximum of 2.")),
                result.errors());
    }
}
