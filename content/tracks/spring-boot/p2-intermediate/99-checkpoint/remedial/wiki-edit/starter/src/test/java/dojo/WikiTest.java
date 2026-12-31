package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class WikiTest {
    @Autowired
    WikiRepository pages;

    @Autowired
    WikiService wiki;

    @Test
    void saving_gives_the_next_version() {
        pages.save(new WikiPage("tea", "Boil water."));
        assertEquals(new PageView("tea", "Boil fresh water.", 1), wiki.edit("tea", new PageEdit("Boil fresh water.", 0)));
    }
}
