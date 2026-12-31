package dojo;

import java.util.NoSuchElementException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class WikiController {
    private final WikiService wiki;

    public WikiController(WikiService wiki) {
        this.wiki = wiki;
    }

    @PutMapping("/pages/{slug}")
    public PageView edit(@PathVariable String slug, @RequestBody PageEdit edit) {
        return wiki.edit(slug, edit);
    }

    @ExceptionHandler
    ProblemDetail unknown(NoSuchElementException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, "no such page");
    }

    @ExceptionHandler
    ProblemDetail changed(ObjectOptimisticLockingFailureException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, "somebody else changed this page");
    }
}
