namespace Dojo;

/// <summary>An endpoint parameter with the user of the X-User header. Without one, the answer is a 401.</summary>
public sealed record Caller(string User)
{
    /// <summary>ASP.NET Core calls it to fill the parameter.</summary>
    public static ValueTask<Caller?> BindAsync(HttpContext context)
    {
        var user = context.Request.Headers["X-User"].ToString();
        return user.Length > 0
            ? ValueTask.FromResult<Caller?>(new Caller(user))
            : throw StatementsException.Unauthenticated();
    }
}
