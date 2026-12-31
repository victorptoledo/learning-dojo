package dojo;

import org.springframework.web.bind.annotation.RestController;

@RestController
public class OpenController {
    public record Answer(boolean open, String message) {}

    // todo: GET /open
}
