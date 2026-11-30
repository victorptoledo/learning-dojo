package dojo.split;

import java.util.List;

/** The calls a split turns into network calls. */
public record CallReport(int remoteCallsPerRequest, List<String> remoteEdges, List<String> chatty) {}
