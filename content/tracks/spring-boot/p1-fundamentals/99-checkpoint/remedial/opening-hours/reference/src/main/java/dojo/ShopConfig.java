package dojo;

import java.time.Clock;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(ShopProperties.class)
public class ShopConfig {
    @Bean
    Clock clock() {
        return Clock.systemDefaultZone();
    }
}
