package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class JobRunnerTest {
    @Test
    void a_job_that_works() throws Exception {
        var runner = new JobRunner(failures -> java.util.Optional.empty(), 2);
        assertEquals(List.of(new Outcome.Done<>("printed", 1)), runner.runAll(List.of(() -> "printed")));
        assertEquals(1, runner.attempts());
    }
}
