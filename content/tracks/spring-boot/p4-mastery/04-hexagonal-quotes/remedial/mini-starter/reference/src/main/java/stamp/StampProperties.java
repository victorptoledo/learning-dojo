package stamp;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.boot.context.properties.bind.DefaultValue;

@ConfigurationProperties("stamp")
public record StampProperties(@DefaultValue("DOC") String prefix) {}
