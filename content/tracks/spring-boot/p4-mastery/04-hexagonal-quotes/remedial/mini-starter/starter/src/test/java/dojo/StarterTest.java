package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;
import org.springframework.boot.autoconfigure.AutoConfigurations;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;
import stamp.StampAutoConfiguration;
import stamp.Stamper;

class StarterTest {
    @Test
    void the_bean_appears_by_itself() {
        new ApplicationContextRunner().withConfiguration(AutoConfigurations.of(StampAutoConfiguration.class))
                .run(context -> assertEquals("DOC-000001", context.getBean(Stamper.class).next()));
    }
}
