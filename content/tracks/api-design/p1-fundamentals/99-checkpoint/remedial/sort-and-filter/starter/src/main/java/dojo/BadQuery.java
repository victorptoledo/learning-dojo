package dojo;

import java.util.List;

public class BadQuery extends RuntimeException {
    public final List<String> mistakes;

    public BadQuery(List<String> mistakes) {
        super(String.join("; ", mistakes));
        this.mistakes = List.copyOf(mistakes);
    }
}
