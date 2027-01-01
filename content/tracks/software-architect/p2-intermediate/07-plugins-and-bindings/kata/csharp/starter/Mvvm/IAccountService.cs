namespace Dojo.Mvvm;

/// <summary>The model side: creates accounts.</summary>
public interface IAccountService
{
    /// <exception cref="AccountTakenException">The email is in use.</exception>
    Task CreateAsync(string email, string password);
}

public sealed class AccountTakenException(string email) : Exception($"email already registered: {email}");
