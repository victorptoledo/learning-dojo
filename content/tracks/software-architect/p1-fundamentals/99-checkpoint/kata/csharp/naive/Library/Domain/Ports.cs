namespace Dojo.Library.Domain;

/// <summary>Driven port: the catalogue.</summary>
public interface IBooks
{
    Book? Find(string isbn);
}

/// <summary>Driven port: the open loans.</summary>
public interface ILoans
{
    IReadOnlyList<Loan> ByMember(string memberId);

    Loan? ByIsbn(string isbn);

    void Add(Loan loan);

    void Remove(string isbn);
}

/// <summary>Driven port: telling a member something.</summary>
public interface INotifier
{
    void Send(string memberId, string message);
}
