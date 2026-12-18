package dojo.retry;

import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.core.annotation.Order;
import org.springframework.dao.OptimisticLockingFailureException;
import org.springframework.stereotype.Component;

/**
 * Runs outside the transaction advice (whose order is the lowest precedence), so every attempt
 * gets a fresh transaction and a fresh read of the row.
 */
@Aspect
@Component
@Order(2)
public class RetryAspect {
    @Around("@annotation(retry)")
    public Object retry(ProceedingJoinPoint call, RetryOnConflict retry) throws Throwable {
        for (int attempt = 1; ; attempt++) {
            try {
                return call.proceed();
            } catch (OptimisticLockingFailureException e) {
                if (attempt >= retry.attempts()) {
                    throw e;
                }
            }
        }
    }
}
