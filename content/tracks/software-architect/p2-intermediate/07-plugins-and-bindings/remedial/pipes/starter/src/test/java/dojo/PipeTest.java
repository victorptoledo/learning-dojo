package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class PipeTest {
    @Test
    void long_words_in_capitals() {
        var pipe = Pipe.<String>start().split(line -> List.of(line.split(" "))).filter(word -> word.length() > 3).map(String::toUpperCase);
        assertEquals(List.of("WATER", "FLOWS", "PIPE"), pipe.run(List.of("water flows", "in a pipe")));
    }
}
