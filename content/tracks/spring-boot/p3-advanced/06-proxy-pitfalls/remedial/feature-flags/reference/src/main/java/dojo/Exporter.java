package dojo;

import org.springframework.stereotype.Component;

@Component
public class Exporter {
    @Feature("export")
    public String export(String name) {
        return name + ".csv";
    }
}
