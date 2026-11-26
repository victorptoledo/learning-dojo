package dojo.domain;

import dojo.adapters.ConsoleTransferLog;
import dojo.adapters.InMemoryBank;
import dojo.adapters.LegacyFxRates;
import dojo.legacy.LegacyFxFeed;
import java.math.BigDecimal;
import java.math.RoundingMode;

/**
 * Naive: the use case works through its ports, but a handy constructor wires the real adapters
 * itself, so the domain now depends on them. The structure tests must catch it.
 */
public class TransferService {
    private final Accounts accounts;
    private final ExchangeRates rates;
    private final Transactions transactions;
    private final TransferLog log;

    public TransferService(Accounts accounts, ExchangeRates rates, Transactions transactions, TransferLog log) {
        this.accounts = accounts;
        this.rates = rates;
        this.transactions = transactions;
        this.log = log;
    }

    public TransferService(InMemoryBank bank, LegacyFxFeed feed) {
        this(bank, new LegacyFxRates(feed), bank, new ConsoleTransferLog());
    }

    public Transfer transfer(String fromId, String toId, long cents) {
        if (cents <= 0) {
            throw new IllegalArgumentException("amount must be positive");
        }
        if (fromId.equals(toId)) {
            throw new IllegalArgumentException("cannot transfer to the same account");
        }
        Transfer transfer = transactions.inTransaction(() -> {
            Account from = load(fromId);
            Account to = load(toId);
            BigDecimal rate = from.currency().equals(to.currency())
                    ? BigDecimal.ONE
                    : rates.rate(from.currency(), to.currency());
            long credited = rate.multiply(BigDecimal.valueOf(cents)).setScale(0, RoundingMode.HALF_EVEN).longValueExact();
            accounts.save(from.withdraw(cents));
            accounts.save(to.deposit(credited));
            return new Transfer(fromId, toId, cents, credited, rate);
        });
        log.record(transfer);
        return transfer;
    }

    private Account load(String id) {
        return accounts.find(id).orElseThrow(() -> new IllegalArgumentException("unknown account: " + id));
    }
}
