namespace Dojo;

/// <summary>Half done: records and helpers, but the member type is still a string compared in here.</summary>
public class LibraryService
{
    private const long FineLimitCents = 500;

    private readonly Dictionary<string, Book> books = [];
    private readonly Dictionary<string, Member> members = [];
    private readonly Dictionary<string, Loan> loans = [];
    private readonly Dictionary<string, long> fines = [];
    private readonly List<string> outbox = [];

    public void AddBook(string isbn, string? title)
    {
        RequireText(isbn, "isbn is required");
        RequireText(title, "title is required");
        if (books.ContainsKey(isbn)) throw new ArgumentException($"book exists: {isbn}");
        books[isbn] = new Book(isbn, title!);
    }

    public void AddMember(string id, string type)
    {
        RequireText(id, "member id is required");
        MemberType.Parse(type);
        if (members.ContainsKey(id)) throw new ArgumentException($"member exists: {id}");
        members[id] = new Member(id, type);
        fines[id] = 0;
    }

    public DateOnly Borrow(string memberId, string isbn, DateOnly today)
    {
        var member = FindMember(memberId);
        var book = FindBook(isbn);
        if (loans.ContainsKey(isbn)) throw new InvalidOperationException($"already on loan: {isbn}");
        if (fines[memberId] > FineLimitCents) throw new InvalidOperationException($"unpaid fines: {memberId}");
        if (LoansOf(member) >= MaxLoans(member.Type)) throw new InvalidOperationException($"loan limit reached: {memberId}");
        var loan = new Loan(member, book, today.AddDays(LoanDays(member.Type)));
        loans[isbn] = loan;
        outbox.Add($"{memberId}: you borrowed \"{book.Title}\", due {loan.Due:yyyy-MM-dd}");
        return loan.Due;
    }

    public long GiveBack(string memberId, string isbn, DateOnly today)
    {
        if (!loans.TryGetValue(isbn, out var loan) || loan.Member.Id != memberId)
        {
            throw new InvalidOperationException($"{memberId} has not borrowed {isbn}");
        }
        var daysLate = loan.DaysLate(today);
        var fee = LateFee(loan.Member.Type, daysLate);
        loans.Remove(isbn);
        fines[memberId] += fee;
        if (fee > 0)
        {
            outbox.Add($"{memberId}: \"{loan.Book.Title}\" was {daysLate} days late, fee {Money.Format(fee)}");
        }
        return fee;
    }

    public void PayFine(string memberId, long cents)
    {
        FindMember(memberId);
        if (cents <= 0) throw new ArgumentException("payment must be positive");
        var owed = fines[memberId];
        if (cents > owed) throw new ArgumentException($"payment exceeds fines: {owed}");
        fines[memberId] = owed - cents;
    }

    public long Fines(string memberId)
    {
        FindMember(memberId);
        return fines[memberId];
    }

    public string OverdueReport(DateOnly today) => Dojo.OverdueReport.Render(loans.Values, today);

    public IReadOnlyList<string> Outbox() => [.. outbox];

    private Member FindMember(string id) =>
        members.GetValueOrDefault(id) ?? throw new ArgumentException($"unknown member: {id}");

    private Book FindBook(string isbn) =>
        books.GetValueOrDefault(isbn) ?? throw new ArgumentException($"unknown book: {isbn}");

    private int LoansOf(Member member) => loans.Values.Count(loan => loan.Member == member);

    private static int MaxLoans(string type) => type == "student" ? 3 : type == "staff" ? 10 : 1;

    private static int LoanDays(string type) => type == "student" ? 14 : type == "staff" ? 28 : 7;

    private static long LateFee(string type, long daysLate) =>
        type == "student" ? Math.Min(500, daysLate * 10) : type == "staff" ? 0 : daysLate * 50;

    private static void RequireText(string? text, string message)
    {
        if (string.IsNullOrWhiteSpace(text)) throw new ArgumentException(message);
    }
}
