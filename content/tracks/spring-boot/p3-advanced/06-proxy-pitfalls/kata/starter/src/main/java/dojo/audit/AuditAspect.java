package dojo.audit;

import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;

@Aspect
@Component
public class AuditAspect {
    private final AuditLog log;

    public AuditAspect(AuditLog log) {
        this.log = log;
    }

    // TODO: this pointcut matches nothing, and nothing is recorded.
    @Around("execution(* dojo.nowhere..*(..))")
    public Object audit(ProceedingJoinPoint call) throws Throwable {
        return call.proceed();
    }
}
