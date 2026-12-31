package dojo;

import java.util.Map;

@FunctionalInterface
public interface Server {
    Response get(String url, Map<String, String> requestHeaders);
}
