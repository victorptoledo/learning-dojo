package stamp;

import org.springframework.boot.autoconfigure.AutoConfiguration;
import org.springframework.boot.autoconfigure.condition.ConditionalOnMissingBean;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;

@AutoConfiguration
@EnableConfigurationProperties(StampProperties.class)
@ConditionalOnProperty(name = "stamp.enabled", matchIfMissing = true)
public class StampAutoConfiguration {
    @Bean
    @ConditionalOnMissingBean
    Stamper stamper(StampProperties properties) {
        return new CountingStamper(properties.prefix());
    }
}
