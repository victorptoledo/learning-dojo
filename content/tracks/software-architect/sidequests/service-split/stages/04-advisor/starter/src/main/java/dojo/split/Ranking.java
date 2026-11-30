package dojo.split;

import java.util.List;

/** One candidate split, judged: accepted when it has no reasons against it. */
public record Ranking(String name, boolean accepted, List<String> reasons, int remoteCalls, int worstLatencyMs) {}
