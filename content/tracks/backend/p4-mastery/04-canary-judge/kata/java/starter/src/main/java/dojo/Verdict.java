package dojo;

import java.util.List;

public record Verdict(Decision decision, List<String> reasons) {
}
