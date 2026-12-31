namespace Dojo.Legacy.Crm;

/// <summary>The legacy CRM's client library. Do not change it.</summary>
public sealed class CrmClient
{
    private readonly Dictionary<string, IReadOnlyDictionary<string, string>> records = [];

    /// <summary>Adds a record, as the CRM's nightly import would.</summary>
    public void Load(string custNo, IReadOnlyDictionary<string, string> record) => records[custNo] = record;

    /// <summary>The raw record, or null when the customer number is unknown.</summary>
    public IReadOnlyDictionary<string, string>? FetchCustomer(string custNo) => records.GetValueOrDefault(custNo);
}
