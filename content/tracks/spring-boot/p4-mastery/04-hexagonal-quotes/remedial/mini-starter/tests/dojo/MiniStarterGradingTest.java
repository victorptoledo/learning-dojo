package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.stream.StreamSupport;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.autoconfigure.AutoConfiguration;
import org.springframework.boot.autoconfigure.AutoConfigurations;
import org.springframework.boot.context.annotation.ImportCandidates;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;
import stamp.StampAutoConfiguration;
import stamp.Stamper;

@SpringBootTest
class MiniStarterGradingTest {
    @Autowired(required = false)
    Stamper stamper;

    static ApplicationContextRunner library() {
        return new ApplicationContextRunner().withConfiguration(AutoConfigurations.of(StampAutoConfiguration.class));
    }

    @Test
    void a_real_application_finds_the_library() {
        assertNotNull(stamper, "the application did not find the auto-configuration");
        assertTrue(stamper.next().startsWith("INV-"));
    }

    @Test
    void the_file_names_the_class() {
        var names = StreamSupport.stream(ImportCandidates.load(AutoConfiguration.class, getClass().getClassLoader()).spliterator(), false);
        assertTrue(names.anyMatch("stamp.StampAutoConfiguration"::equals));
        assertNotNull(StampAutoConfiguration.class.getAnnotation(AutoConfiguration.class), "use @AutoConfiguration");
    }

    @Test
    void the_prefix_is_a_setting() {
        library().withPropertyValues("stamp.prefix=TAX").run(context -> {
            Stamper tax = context.getBean(Stamper.class);
            assertEquals("TAX-000001", tax.next());
            assertEquals("TAX-000002", tax.next());
        });
        library().run(context -> assertEquals("DOC-000001", context.getBean(Stamper.class).next()));
    }

    @Test
    void it_can_be_switched_off() {
        library().withPropertyValues("stamp.enabled=true").run(context -> assertEquals(1, context.getBeansOfType(Stamper.class).size()));
        library().withPropertyValues("stamp.enabled=false").run(context -> {
            assertNull(context.getStartupFailure());
            assertEquals(0, context.getBeansOfType(Stamper.class).size());
        });
    }

    @Test
    void the_stamper_of_the_application_wins() {
        library().run(context -> assertEquals(1, context.getBeansOfType(Stamper.class).size()));
        library().withBean("mine", Stamper.class, () -> () -> "my own id").run(context -> {
            assertNull(context.getStartupFailure());
            assertEquals("my own id", context.getBean(Stamper.class).next());
        });
    }
}
