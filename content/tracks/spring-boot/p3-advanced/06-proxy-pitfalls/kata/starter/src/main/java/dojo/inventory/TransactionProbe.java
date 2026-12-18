package dojo.inventory;

import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;

/** Given: counts the attempts and how the transaction around each one ended. */
@Component
public class TransactionProbe {
    private int attempts;
    private int commits;
    private int rollbacks;

    public void watch() {
        attempts++;
        if (TransactionSynchronizationManager.isSynchronizationActive()) {
            TransactionSynchronizationManager.registerSynchronization(new TransactionSynchronization() {
                @Override
                public void afterCompletion(int status) {
                    if (status == STATUS_COMMITTED) {
                        commits++;
                    } else {
                        rollbacks++;
                    }
                }
            });
        }
    }

    public int attempts() {
        return attempts;
    }

    public int commits() {
        return commits;
    }

    public int rollbacks() {
        return rollbacks;
    }

    public void reset() {
        attempts = 0;
        commits = 0;
        rollbacks = 0;
    }
}
