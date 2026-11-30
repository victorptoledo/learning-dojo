using Xunit;

namespace Dojo.Tests;

/// <summary>
/// Characterisation tests: they pin today's behaviour of QuoteService, so they pass before and
/// after the refactoring. Keep them green while you move the code.
/// </summary>
public class QuoteServiceTests
{
    private readonly AuditLog audit = new();
    private readonly SalesTeamMail mail = new();
    private readonly QuoteService service;

    public QuoteServiceTests() => service = new QuoteService(audit, mail);

    [Fact]
    public void A_plain_quote_only_pays_tax()
    {
        var quote = service.Quote("ana", "chair", 2, 5000, false, null, false);
        Assert.Equal(12_300, quote.Cents);
        Assert.Equal(["tax 23%"], quote.Adjustments);
        Assert.Equal(["ana chair x2 = 12300"], audit.Entries);
        Assert.Empty(mail.Outbox);
    }

    [Fact]
    public void Every_rule_applies_in_order()
    {
        var quote = service.Quote("bo", "desk", 10, 10_000, true, "SAVE5", true);
        // 100000 -5% = 95000, -10% = 85500, -500 = 85000, +1500 = 86500, +23% = 106395
        Assert.Equal(106_395, quote.Cents);
        Assert.Equal(["bulk -5%", "vip -10%", "coupon SAVE5", "express +15.00", "tax 23%"], quote.Adjustments);
        Assert.Equal(["Big quote for bo: 106395"], mail.Outbox);
    }

    [Fact]
    public void Bad_requests_are_refused()
    {
        Assert.Throws<ArgumentException>(() => service.Quote(" ", "desk", 1, 100, false, null, false));
        Assert.Throws<ArgumentException>(() => service.Quote("ana", "desk", 0, 100, false, null, false));
    }
}
