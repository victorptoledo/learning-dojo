namespace Dojo;

/// <summary>The HTTP side of the API.</summary>
public static class StatementsApi
{
    public static WebApplication Build(WebApplicationBuilder builder, AccountService accounts, SloTracker slo)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        // TODO: add SloMiddleware: app.UseMiddleware<SloMiddleware>(slo). Before or after the next line?
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        // TODO: map the four endpoints.
        app.MapGet("/slo", slo.Report);
        return app;
    }
}
