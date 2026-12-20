package dojo;

/** Who really sent a request: the client's address, the scheme it used and the host it asked for. */
public record ClientInfo(String ip, String scheme, String host) {}
