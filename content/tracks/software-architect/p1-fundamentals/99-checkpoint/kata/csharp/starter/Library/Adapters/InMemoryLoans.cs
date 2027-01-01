using Dojo.Library.Domain;

namespace Dojo.Library.Adapters;

/// <summary>Driven adapter: the open loans, in memory.</summary>
public sealed class InMemoryLoans
{
    public static readonly InMemoryLoans Instance = new();

    private readonly List<Loan> loans = [];

    public IReadOnlyList<Loan> ByMember(string memberId) => loans.FindAll(loan => loan.MemberId == memberId);

    public Loan? ByIsbn(string isbn) => loans.Find(loan => loan.Isbn == isbn);

    public void Add(Loan loan) => loans.Add(loan);

    public void Remove(string isbn) => loans.RemoveAll(loan => loan.Isbn == isbn);
}
