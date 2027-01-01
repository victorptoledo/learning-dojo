using System.Text.RegularExpressions;

namespace Dojo.Mvvm;

/// <summary>The view model of a sign-up form: no UI types, only observables and commands.</summary>
public sealed partial class SignUpViewModel
{
    private readonly IAccountService accounts;
    private bool busy;

    public SignUpViewModel(IAccountService accounts)
    {
        this.accounts = accounts;
        Email.Subscribe(_ => Update());
        Password.Subscribe(_ => Update());
    }

    public Observable<string> Email { get; } = new("");

    public Observable<string> Password { get; } = new("");

    public Observable<string?> EmailError { get; } = new(null);

    public Observable<string?> PasswordError { get; } = new(null);

    public Observable<bool> CanSubmit { get; } = new(false);

    public Observable<string> Status { get; } = new("");

    public async Task<bool> SubmitAsync()
    {
        if (!CanSubmit.Value)
        {
            return false;
        }

        busy = true;
        Update();
        Status.Value = "Creating account...";
        try
        {
            await accounts.CreateAsync(Email.Value.Trim(), Password.Value);
            Status.Value = "Account created";
            Password.Value = "";
            return true;
        }
        catch (AccountTakenException)
        {
            Status.Value = "Email already registered";
            return false;
        }
        finally
        {
            busy = false;
            Update();
        }
    }

    [GeneratedRegex(@"^[^\s@]+@[^\s@]+\.[^\s@]+$")]
    private static partial Regex ValidEmail();

    private void Update()
    {
        var email = Email.Value.Trim();
        var valid = ValidEmail().IsMatch(email);
        var longEnough = Password.Value.Length >= 8;
        EmailError.Value = valid || email == "" ? null : "Enter a valid email";
        PasswordError.Value = longEnough || Password.Value == "" ? null : "At least 8 characters";
        CanSubmit.Value = valid && longEnough && !busy;
    }
}
