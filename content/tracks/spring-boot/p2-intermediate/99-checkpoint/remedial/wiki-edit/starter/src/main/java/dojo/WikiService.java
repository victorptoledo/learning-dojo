package dojo;

import org.springframework.stereotype.Service;

@Service
public class WikiService {
    private final WikiRepository pages;

    public WikiService(WikiRepository pages) {
        this.pages = pages;
    }

    public PageView edit(String slug, PageEdit edit) {
        throw new UnsupportedOperationException("todo edit");
    }
}
