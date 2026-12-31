package dojo;

import org.springframework.stereotype.Component;

@Component
public class Reports {
    private final Exporter exporter;

    public Reports(Exporter exporter) {
        this.exporter = exporter;
    }

    public String export(String name) {
        return exporter.export(name);
    }

    public String weekly() {
        return "weekly: " + exporter.export("week");
    }

    public String title() {
        return "Reports";
    }
}
