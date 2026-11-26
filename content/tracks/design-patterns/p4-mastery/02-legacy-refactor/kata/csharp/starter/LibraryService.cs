namespace Dojo;

/// <summary>
/// The library's whole back office in one class, grown over eight years. It works, and the
/// characterisation tests prove it. Your job is to make it changeable without changing what it
/// does. See README.md for the rules.
/// </summary>
public class LibraryService
{
    // isbn -> {title, "in" or "out"}
    private readonly Dictionary<string, string[]> books = [];
    // member id -> "student", "staff" or "guest"
    private readonly Dictionary<string, string> members = [];
    // isbn -> {member id, due date}
    private readonly Dictionary<string, object[]> loans = [];
    // member id -> unpaid fines in cents
    private readonly Dictionary<string, long> fines = [];
    private readonly List<string> outbox = [];

    public void AddBook(string isbn, string? title)
    {
        if (string.IsNullOrWhiteSpace(isbn)) throw new ArgumentException("isbn is required");
        if (string.IsNullOrWhiteSpace(title)) throw new ArgumentException("title is required");
        if (books.ContainsKey(isbn)) throw new ArgumentException($"book exists: {isbn}");
        books[isbn] = [title, "in"];
    }

    public void AddMember(string id, string type)
    {
        if (string.IsNullOrWhiteSpace(id)) throw new ArgumentException("member id is required");
        if (type != "student" && type != "staff" && type != "guest")
        {
            throw new ArgumentException($"unknown member type: {type}");
        }
        if (members.ContainsKey(id)) throw new ArgumentException($"member exists: {id}");
        members[id] = type;
        fines[id] = 0;
    }

    public DateOnly Borrow(string memberId, string isbn, DateOnly today)
    {
        if (!members.TryGetValue(memberId, out var type)) throw new ArgumentException($"unknown member: {memberId}");
        if (!books.TryGetValue(isbn, out var book)) throw new ArgumentException($"unknown book: {isbn}");
        if (book[1] == "out") throw new InvalidOperationException($"already on loan: {isbn}");
        if (fines[memberId] > 500) throw new InvalidOperationException($"unpaid fines: {memberId}");
        var count = 0;
        foreach (var loan in loans.Values)
        {
            if ((string)loan[0] == memberId) count++;
        }
        int max;
        if (type == "student")
        {
            max = 3;
        }
        else if (type == "staff")
        {
            max = 10;
        }
        else
        {
            max = 1;
        }
        if (count >= max) throw new InvalidOperationException($"loan limit reached: {memberId}");
        DateOnly due;
        if (type == "student")
        {
            due = today.AddDays(14);
        }
        else if (type == "staff")
        {
            due = today.AddDays(28);
        }
        else
        {
            due = today.AddDays(7);
        }
        book[1] = "out";
        loans[isbn] = [memberId, due];
        outbox.Add($"{memberId}: you borrowed \"{book[0]}\", due {due:yyyy-MM-dd}");
        return due;
    }

    public long GiveBack(string memberId, string isbn, DateOnly today)
    {
        if (!loans.TryGetValue(isbn, out var loan) || (string)loan[0] != memberId)
        {
            throw new InvalidOperationException($"{memberId} has not borrowed {isbn}");
        }
        var due = (DateOnly)loan[1];
        long daysLate = Math.Max(0, today.DayNumber - due.DayNumber);
        var type = members[memberId];
        long fee;
        if (type == "student")
        {
            fee = Math.Min(500, daysLate * 10);
        }
        else if (type == "staff")
        {
            fee = 0;
        }
        else
        {
            fee = daysLate * 50;
        }
        loans.Remove(isbn);
        books[isbn][1] = "in";
        fines[memberId] += fee;
        if (fee > 0)
        {
            outbox.Add($"{memberId}: \"{books[isbn][0]}\" was {daysLate} days late, fee {fee / 100}.{fee % 100:D2}");
        }
        return fee;
    }

    public void PayFine(string memberId, long cents)
    {
        if (!members.ContainsKey(memberId)) throw new ArgumentException($"unknown member: {memberId}");
        if (cents <= 0) throw new ArgumentException("payment must be positive");
        var owed = fines[memberId];
        if (cents > owed) throw new ArgumentException($"payment exceeds fines: {owed}");
        fines[memberId] = owed - cents;
    }

    public long Fines(string memberId)
    {
        if (!members.ContainsKey(memberId)) throw new ArgumentException($"unknown member: {memberId}");
        return fines[memberId];
    }

    public string OverdueReport(DateOnly today)
    {
        var lines = new SortedDictionary<string, string>(StringComparer.Ordinal);
        foreach (var (isbn, loan) in loans)
        {
            var due = (DateOnly)loan[1];
            if (due < today)
            {
                var days = today.DayNumber - due.DayNumber;
                var memberId = (string)loan[0];
                lines[$"{memberId}|{isbn}"] = $"{memberId} {books[isbn][0]} ({days} days)";
            }
        }
        if (lines.Count == 0) return "Nothing overdue";
        var output = $"Overdue on {today:yyyy-MM-dd}:";
        foreach (var line in lines.Values)
        {
            output += $"\n- {line}";
        }
        return output;
    }

    public IReadOnlyList<string> Outbox() => [.. outbox];
}
