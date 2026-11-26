using System.Text.RegularExpressions;
using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class QuoteGradingTests
{
    private static QuoteRequest.Builder Desk() => QuoteRequest.NewBuilder().Customer("cy").Product("desk").UnitCents(10_000);

    [Fact]
    public void The_builder_has_defaults_and_validates()
    {
        var request = QuoteRequest.NewBuilder().Customer("ana").Product("pen").Build();
        Assert.Equal(new QuoteRequest("ana", "pen", 1, 0, false, null, false), request);
        Assert.True(IsRecord(typeof(QuoteRequest)), "QuoteRequest should be a record");
        var noCustomer = Assert.ThrowsAny<ArgumentException>(() => QuoteRequest.NewBuilder().Product("pen").Build());
        Assert.Equal("customer is required", noCustomer.Message);
        Assert.ThrowsAny<ArgumentException>(() => Desk().Quantity(0).Build());
        Assert.ThrowsAny<ArgumentException>(() => Desk().UnitCents(-1).Build());
        Assert.ThrowsAny<ArgumentException>(() => QuoteRequest.NewBuilder().Customer("a").Build());
    }

    [Fact]
    public void The_standard_steps_price_like_before()
    {
        var engine = new QuoteEngine(PricingSteps.Standard());
        var quote = engine.Quote(Desk().Quantity(12).Vip(true).Coupon("SAVE5").Build());
        // 120000 -5% = 114000, -10% = 102600, -500 = 102100, +23% = 125583
        Assert.Equal(125_583, quote.Cents);
        Assert.Equal(["bulk -5%", "vip -10%", "coupon SAVE5", "tax 23%"], quote.Adjustments);
        var free = engine.Quote(QuoteRequest.NewBuilder().Customer("ana").Product("free sample").Build());
        Assert.Equal(("ana", 0L), (free.Customer, free.Cents));
        Assert.Equal(["tax 23%"], free.Adjustments);
        var tiny = engine.Quote(QuoteRequest.NewBuilder().Customer("b").Product("x").UnitCents(300).Coupon("SAVE5").Build());
        Assert.Equal(0, tiny.Cents);
    }

    [Fact]
    public void Each_step_works_alone()
    {
        var request = Desk().Quantity(10).Express(true).Build();
        var start = new Quote("cy", 100_000, []);
        Assert.Equal(95_000, PricingSteps.BulkDiscount(request, start).Cents);
        Assert.Same(start, PricingSteps.VipDiscount(request, start));
        Assert.Equal(101_500, PricingSteps.ExpressShipping(request, start).Cents);
        Assert.Equal(123_000, PricingSteps.Tax(request, start).Cents);
    }

    [Fact]
    public void New_steps_plug_in_anywhere_in_the_chain()
    {
        PricingStep halfPrice = (_, quote) => quote.Adjusted(quote.Cents / 2, "black friday -50%");
        var steps = PricingSteps.Standard().ToList();
        steps.Insert(steps.Count - 1, halfPrice);
        var quote = new QuoteEngine(steps).Quote(Desk().Quantity(2).Build());
        Assert.Equal(12_300, quote.Cents);
        Assert.Equal(["black friday -50%", "tax 23%"], quote.Adjustments);
        Assert.Equal(20_000, new QuoteEngine([]).Quote(Desk().Quantity(2).Build()).Cents);
    }

    [Fact]
    public void Listeners_hear_every_quote_until_they_unsubscribe()
    {
        var engine = new QuoteEngine(PricingSteps.Standard());
        var heard = new List<string>();
        using (engine.Subscribe((request, quote) => heard.Add($"{request.Product}={quote.Cents}")))
        {
            engine.Quote(Desk().Build());
        }
        engine.Quote(Desk().Build());
        Assert.Equal(["desk=12300"], heard);
    }

    [Fact]
    public void A_failing_listener_breaks_neither_the_quote_nor_the_others()
    {
        var engine = new QuoteEngine(PricingSteps.Standard());
        var heard = new List<long>();
        engine.Subscribe((_, _) => throw new InvalidOperationException("mail server down"));
        engine.Subscribe((_, quote) => heard.Add(quote.Cents));
        Assert.Equal(12_300, engine.Quote(Desk().Build()).Cents);
        Assert.Equal([12_300L], heard);
        Assert.Equal(1, engine.FailedNotifications);
    }

    [Fact]
    public void The_old_service_still_audits_and_mails()
    {
        var audit = new AuditLog();
        var mail = new SalesTeamMail();
        var service = new QuoteService(audit, mail);
        service.Quote("dee", "sofa", 1, 90_000, false, null, false);
        service.Quote("eve", "lamp", 1, 1_000, false, "SAVE5", false);
        Assert.Equal(["dee sofa x1 = 110700", "eve lamp x1 = 615"], audit.Entries);
        Assert.Equal(["Big quote for dee: 110700"], mail.Outbox);
    }

    [Fact]
    public void Structure_the_engine_knows_no_rule_and_no_listener()
    {
        var engine = Code("QuoteEngine.cs");
        foreach (var forbidden in new[] { "vip", "express", "coupon", "AuditLog", "SalesTeamMail", "audit", "mail", @"100_?000", @"\b23\b" })
        {
            Assert.False(Regex.IsMatch(engine, forbidden, RegexOptions.IgnoreCase), $"QuoteEngine should only run steps and notify listeners; found {forbidden}");
        }
        Assert.DoesNotContain("SAVE5", RawSource("QuoteEngine.cs"));
        Assert.True(typeof(PricingStep).IsSubclassOf(typeof(Delegate)) && typeof(QuoteListener).IsSubclassOf(typeof(Delegate)));
    }
}
