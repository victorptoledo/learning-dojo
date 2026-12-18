package dojo.audit;

import java.util.List;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;

/** Outermost advice: one entry per call, whatever happens inside (retries included). */
@Aspect
@Component
@Order(1)
public class AuditAspect {
    private final AuditLog log;

    public AuditAspect(AuditLog log) {
        this.log = log;
    }

    @Around("@annotation(dojo.audit.Audited)")
    public Object audit(ProceedingJoinPoint call) throws Throwable {
        String method = call.getSignature().getDeclaringType().getSimpleName() + "." + call.getSignature().getName();
        List<Object> args = List.of(call.getArgs());
        try {
            Object result = call.proceed();
            log.add(new AuditEntry(method, args, "ok"));
            return result;
        } catch (Throwable e) {
            log.add(new AuditEntry(method, args, e.getClass().getSimpleName()));
            throw e;
        }
    }
}
