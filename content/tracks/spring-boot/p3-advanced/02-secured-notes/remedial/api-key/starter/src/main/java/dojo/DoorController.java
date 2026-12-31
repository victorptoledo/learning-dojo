package dojo;

import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class DoorController {
    @GetMapping("/status")
    String status() {
        return "ok";
    }

    @GetMapping("/doors/{id}")
    String look(@PathVariable String id, Authentication who) {
        return who.getName() + " sees " + id;
    }

    @PostMapping("/doors/{id}/open")
    String open(@PathVariable String id, Authentication who) {
        return who.getName() + " opened " + id;
    }
}
