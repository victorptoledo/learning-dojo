package dojo;

import org.springframework.stereotype.Component;

@Component
public class Reports {
    @Feature("export")
    public String export(String name) {
        return name + ".csv";
    }

    public String weekly() {
        return "weekly: " + export("week");
    }

    public String title() {
        return "Reports";
    }
}
