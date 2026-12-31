package dojo;

import jakarta.validation.Valid;
import java.time.temporal.ChronoUnit;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class StayController {
    @PostMapping("/stays")
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, Long> book(@Valid @RequestBody StayRequest stay) {
        return Map.of("nights", ChronoUnit.DAYS.between(stay.from(), stay.to()));
    }
}
