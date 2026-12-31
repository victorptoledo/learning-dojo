package dojo;

import java.util.Collections;
import java.util.Locale;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ShoutController {
    @GetMapping("/shout/{word}")
    public String shout(@PathVariable String word, @RequestParam(defaultValue = "1") int times) {
        return String.join(" ", Collections.nCopies(times, word.toUpperCase(Locale.ROOT) + "!"));
    }
}
