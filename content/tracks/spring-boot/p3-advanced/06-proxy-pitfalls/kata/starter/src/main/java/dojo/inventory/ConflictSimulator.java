package dojo.inventory;

import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.stereotype.Component;

/** Given: makes the next calls fail as if another transaction had updated the row first. */
@Component
public class ConflictSimulator {
    private int failuresLeft;

    public void failNext(int times) {
        failuresLeft = times;
    }

    public void maybeConflict(String sku) {
        if (failuresLeft > 0) {
            failuresLeft--;
            throw new ObjectOptimisticLockingFailureException(Stock.class, sku);
        }
    }
}
