package dojo;

import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class FeatureTest {
    @Autowired
    Flags flags;

    @Autowired
    Reports reports;

    @Test
    void no_export_while_the_flag_is_off() {
        flags.set();
        assertThrows(FeatureOffException.class, () -> reports.export("may"));
    }
}
