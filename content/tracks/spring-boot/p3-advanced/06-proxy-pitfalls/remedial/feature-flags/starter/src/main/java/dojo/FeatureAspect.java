package dojo;

import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;

@Aspect
@Component
public class FeatureAspect {
    private final Flags flags;

    public FeatureAspect(Flags flags) {
        this.flags = flags;
    }

    // todo: the advice
}
