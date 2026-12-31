package dojo;

import java.util.TreeMap;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/** Answers 400 with the messages by field. An error of the whole record would not have a field. */
@RestControllerAdvice
public class ApiErrors {
    @ExceptionHandler
    ProblemDetail invalid(MethodArgumentNotValidException e) {
        var errors = new TreeMap<String, String>();
        for (FieldError error : e.getBindingResult().getFieldErrors()) {
            errors.put(error.getField(), error.getDefaultMessage());
        }
        ProblemDetail problem = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
        problem.setProperty("errors", errors);
        problem.setProperty("count", e.getBindingResult().getErrorCount());
        return problem;
    }
}
