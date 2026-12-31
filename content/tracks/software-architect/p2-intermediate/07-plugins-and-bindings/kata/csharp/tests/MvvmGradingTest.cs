using Dojo.Mvvm;
using Xunit;

namespace Dojo.Tests;

public class MvvmGradingTest
{
    private readonly List<string> created = [];

    private sealed class FakeAccounts(Func<string, string, Task> create) : IAccountService
    {
        public Task CreateAsync(string email, string password) => create(email, password);
    }

    private SignUpViewModel Form(Task? answer = null) => new(new FakeAccounts(async (email, password) =>
    {
        await (answer ?? Task.CompletedTask);
        created.Add($"{email}/{password}");
    }));

    [Fact]
    public void AnObservableEmitsNowThenOnlyOnChangeUntilUnsubscribed()
    {
        var name = new Observable<string?>("a");
        var seen = new List<string?>();
        using (name.Subscribe(seen.Add))
        {
            name.Value = "b";
            name.Value = "b";
            name.Value = null;
            name.Value = null;
        }

        name.Value = "c";
        Assert.Equal(["a", "b", null], seen);
        Assert.Equal("c", name.Value);
    }

    [Fact]
    public void AListenerMayUnsubscribeWhileBeingNotified()
    {
        var number = new Observable<int>(0);
        var seen = new List<int>();
        var other = new List<int>();
        IDisposable? subscription = null;
        subscription = number.Subscribe(value =>
        {
            seen.Add(value);
            if (value == 1)
            {
                subscription!.Dispose();
            }
        });
        number.Subscribe(other.Add);
        number.Value = 1;
        number.Value = 2;
        Assert.Equal([0, 1], seen);
        Assert.Equal([0, 1, 2], other);
    }

    [Theory]
    [InlineData("ana")]
    [InlineData("ana@")]
    [InlineData("@x.com")]
    [InlineData("ana@x")]
    [InlineData("a@b@c.com")]
    [InlineData("ana@x.")]
    [InlineData("a na@x.com")]
    [InlineData("ana@.com")]
    public void AnInvalidEmailIsAnError(string bad)
    {
        var form = Form();
        Assert.Null(form.EmailError.Value);
        form.Email.Value = bad;
        Assert.Equal("Enter a valid email", form.EmailError.Value);
        form.Email.Value = "ana@example.com";
        Assert.Null(form.EmailError.Value);
        form.Email.Value = bad;
        form.Email.Value = "";
        Assert.Null(form.EmailError.Value);
    }

    [Fact]
    public void AShortPasswordIsAnError()
    {
        var form = Form();
        form.Password.Value = "short";
        Assert.Equal("At least 8 characters", form.PasswordError.Value);
        form.Password.Value = "long enough";
        Assert.Null(form.PasswordError.Value);
    }

    [Fact]
    public async Task CanSubmitFollowsTheInputsAndABoundViewSeesEveryChange()
    {
        var form = Form();
        var button = new List<bool>();
        form.CanSubmit.Subscribe(button.Add);
        form.Email.Value = "ana@example.com";
        form.Password.Value = "secret-pass";
        form.Password.Value = "secret-pass2";
        form.Email.Value = "nope";
        Assert.Equal([false, true, false], button);
        Assert.False(await form.SubmitAsync());
        Assert.Empty(created);
    }

    [Fact]
    public async Task SubmitDisablesTheButtonWhileWorkingAndReportsSuccess()
    {
        var answer = new TaskCompletionSource();
        var form = Form(answer.Task);
        var statuses = new List<string>();
        form.Status.Subscribe(statuses.Add);
        form.Email.Value = "  ana@example.com ";
        form.Password.Value = "secret-pass";
        var submitting = form.SubmitAsync();
        Assert.False(form.CanSubmit.Value);
        Assert.False(await form.SubmitAsync());
        answer.SetResult();
        Assert.True(await submitting);
        Assert.Equal(["ana@example.com/secret-pass"], created);
        Assert.Equal(["", "Creating account...", "Account created"], statuses);
        Assert.Equal("", form.Password.Value);
        Assert.False(form.CanSubmit.Value);
    }

    [Fact]
    public async Task ATakenEmailIsReportedAndTheFormCanBeSubmittedAgain()
    {
        var form = Form(Task.FromException(new AccountTakenException("ana@example.com")));
        form.Email.Value = "ana@example.com";
        form.Password.Value = "secret-pass";
        Assert.False(await form.SubmitAsync());
        Assert.Equal("Email already registered", form.Status.Value);
        Assert.Equal("secret-pass", form.Password.Value);
        Assert.True(form.CanSubmit.Value);
    }
}
