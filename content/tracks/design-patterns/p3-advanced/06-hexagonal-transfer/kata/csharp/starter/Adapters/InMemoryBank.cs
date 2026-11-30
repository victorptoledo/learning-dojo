using Dojo.Domain;

namespace Dojo.Adapters;

/// <summary>The accounts, in a global dictionary that every class reads and writes directly.</summary>
public static class InMemoryBank
{
    public static readonly Dictionary<string, Account> Accounts = [];
}
