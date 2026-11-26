namespace Dojo.Domain;

/// <summary>Driven port: where accounts live (the repository).</summary>
public interface IAccounts
{
    Account? Find(string id);

    void Save(Account account);
}

/// <summary>Driven port: how many units of <c>to</c> one unit of <c>from</c> buys; throws <see cref="RateUnavailableException"/>.</summary>
public interface IExchangeRates
{
    decimal Rate(string from, string to);
}

/// <summary>Driven port: the unit of work. Everything saved inside <c>work</c> commits together or not at all.</summary>
public interface ITransactions
{
    T InTransaction<T>(Func<T> work);
}

/// <summary>Driven port: told about every committed transfer.</summary>
public interface ITransferLog
{
    void Record(Transfer transfer);
}
