namespace Dojo.Mvvm;

/// <summary>The view model of a sign-up form: no UI types, only observables and commands.</summary>
public sealed class SignUpViewModel(IAccountService accounts)
{
    // TODO: recompute EmailError, PasswordError and CanSubmit when an input changes
    public Observable<string> Email { get; } = new("");

    public Observable<string> Password { get; } = new("");

    public Observable<string?> EmailError { get; } = new(null);

    public Observable<string?> PasswordError { get; } = new(null);

    public Observable<bool> CanSubmit { get; } = new(false);

    public Observable<string> Status { get; } = new("");

    public Task<bool> SubmitAsync() => throw new NotImplementedException($"TODO: create the account with {accounts}");
}
