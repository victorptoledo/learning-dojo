package dojo;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Version;

@Entity
public class WikiPage {
    @Id
    private String slug;

    private String text;

    @Version
    private Long version;

    protected WikiPage() {}

    public WikiPage(String slug, String text) {
        this.slug = slug;
        this.text = text;
    }

    public void setText(String text) {
        this.text = text;
    }

    public Long getVersion() {
        return version;
    }

    public PageView view() {
        return new PageView(slug, text, version);
    }
}
