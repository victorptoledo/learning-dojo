namespace Dojo;

/// <summary>Connects the parts of one instance of the API. Written for you.</summary>
public static class Wiring
{
    public static WebApplication Build(
        WebApplicationBuilder builder,
        Database database,
        IRateProvider provider,
        TimeProvider? clock = null,
        Func<TimeSpan, Task>? sleep = null)
    {
        clock ??= TimeProvider.System;
        var retry = new RetryPolicy(3, TimeSpan.FromMilliseconds(100), 2, TimeSpan.FromSeconds(1));
        var breaker = new CircuitBreaker(5, TimeSpan.FromSeconds(30), clock);
        var rates = new ResilientRates(provider, retry, breaker, sleep ?? Task.Delay, database);
        var accounts = new AccountService(database, new EntrySearch(database), rates);
        return StatementsApi.Build(builder, accounts, new SloTracker(clock));
    }
}
