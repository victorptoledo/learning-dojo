namespace Dojo;

/// <summary>The HTTP side of the issue tracker.</summary>
public static class TrackerApi
{
    public static WebApplication Build(WebApplicationBuilder builder, Tracker tracker)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        // TODO: map the five endpoints of the README.
        return app;
    }
}
