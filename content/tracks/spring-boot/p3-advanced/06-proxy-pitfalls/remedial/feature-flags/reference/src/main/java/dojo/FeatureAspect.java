package dojo;

import org.aspectj.lang.JoinPoint;
import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.annotation.Before;
import org.aspectj.lang.reflect.MethodSignature;
import org.springframework.core.annotation.AnnotationUtils;
import org.springframework.stereotype.Component;

@Aspect
@Component
public class FeatureAspect {
    private final Flags flags;

    public FeatureAspect(Flags flags) {
        this.flags = flags;
    }

    @Before("within(dojo..*) && (@annotation(dojo.Feature) || @within(dojo.Feature))")
    public void check(JoinPoint joinPoint) {
        Feature feature = AnnotationUtils.findAnnotation(((MethodSignature) joinPoint.getSignature()).getMethod(), Feature.class);
        if (feature == null) {
            feature = AnnotationUtils.findAnnotation(joinPoint.getTarget().getClass(), Feature.class);
        }
        if (!flags.isOn(feature.value())) {
            throw new FeatureOffException(feature.value());
        }
    }
}
