package dojo;

import java.util.List;

/** What came out of a question. */
public sealed interface Answer<T> {
    record Found<T>(T value) implements Answer<T> {}

    record NobodyKnew<T>(List<String> reasons) implements Answer<T> {}

    record TooLate<T>() implements Answer<T> {}
}
