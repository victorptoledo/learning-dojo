package dojo;

import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class WikiService {
    private final WikiRepository pages;

    public WikiService(WikiRepository pages) {
        this.pages = pages;
    }

    @Transactional
    public PageView edit(String slug, PageEdit edit) {
        WikiPage page = pages.findById(slug).orElseThrow();
        if (page.getVersion() != edit.version()) {
            throw new ObjectOptimisticLockingFailureException(WikiPage.class, slug);
        }
        page.setText(edit.text());
        return pages.saveAndFlush(page).view();
    }
}
