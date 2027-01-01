namespace Dojo;

/// <summary>
/// The invoices of every tenant, ordered by id. Written for you. Ids grow, so new invoices always
/// come after the ones that exist. The seeded tenant northwind has 5,000 invoices.
/// </summary>
public sealed class InvoiceStore
{
    private readonly Lock gate = new();
    private readonly List<Invoice> invoices = [];
    private readonly Ticker ticker;

    public InvoiceStore(Ticker ticker)
    {
        this.ticker = ticker;
        for (var i = 1; i <= 5000; i++)
        {
            Add("northwind", $"Customer {i}", 1000 + i, "EUR", new DateOnly(2026, 6, 30));
        }

        Add("contoso", "Fabrikam", 99_00, "USD", new DateOnly(2026, 7, 15));
    }

    /// <summary>Stores a new open invoice issued now.</summary>
    public Invoice Add(string tenant, string customer, long amountCents, string currency, DateOnly dueDate)
    {
        lock (gate)
        {
            var invoice = new Invoice(
                invoices.Count + 1, tenant, customer, amountCents, currency, dueDate, ticker.Now, Invoice.Open);
            invoices.Add(invoice);
            return invoice;
        }
    }

    /// <summary>Any tenant's invoice with this id, or null.</summary>
    public Invoice? Find(long id)
    {
        lock (gate)
        {
            return id >= 1 && id <= invoices.Count ? invoices[(int)id - 1] : null;
        }
    }

    /// <summary>Every invoice of the tenant, by id.</summary>
    public IReadOnlyList<Invoice> OfTenant(string tenant) => OfTenantAfter(tenant, 0, int.MaxValue);

    /// <summary>At most limit invoices of the tenant whose id is greater than afterId, by id.</summary>
    public IReadOnlyList<Invoice> OfTenantAfter(string tenant, long afterId, int limit)
    {
        lock (gate)
        {
            return
            [
                .. invoices.Skip((int)Math.Min(afterId, invoices.Count))
                    .Where(invoice => invoice.Tenant == tenant)
                    .Take(limit),
            ];
        }
    }

    public void Save(Invoice invoice)
    {
        lock (gate)
        {
            invoices[(int)invoice.Id - 1] = invoice;
        }
    }
}
