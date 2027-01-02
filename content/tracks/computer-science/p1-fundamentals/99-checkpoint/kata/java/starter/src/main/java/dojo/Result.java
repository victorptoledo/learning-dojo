package dojo;

import java.util.List;
import java.util.SortedMap;

/** The state of the machine after the program halted, and what it cost to get there. */
public record Result(
        List<Integer> registers,
        SortedMap<Integer, Integer> memory,
        int cycles,
        int instructions,
        int cacheHits,
        int cacheMisses,
        List<Integer> trace) {}
