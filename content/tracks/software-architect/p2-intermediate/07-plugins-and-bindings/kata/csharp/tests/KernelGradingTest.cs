using Dojo.Microkernel;
using Xunit;

namespace Dojo.Tests;

public class KernelGradingTest
{
    private readonly List<string> started = [];

    private sealed record Clock(long Now);

    private sealed record Greeter(string Greeting);

    private sealed record FakePlugin(string Id, IReadOnlyList<string> Requires, Action<IKernelContext> Body) : IPlugin
    {
        public void Start(IKernelContext context) => Body(context);
    }

    private FakePlugin Plugin(string id, string[]? requires = null, Action<IKernelContext>? body = null) =>
        new(id, requires ?? [], context =>
        {
            started.Add(id);
            body?.Invoke(context);
        });

    private static Kernel KernelWith(params IPlugin[] plugins)
    {
        var kernel = new Kernel();
        foreach (var plugin in plugins)
        {
            kernel.Register(plugin);
        }

        return kernel;
    }

    [Fact]
    public void PluginsStartAfterWhatTheyRequireAndOtherwiseInRegistrationOrder()
    {
        var states = KernelWith(
            Plugin("reports", ["storage", "auth"]), Plugin("auth", ["storage"]), Plugin("ui"), Plugin("storage")).Start();
        Assert.Equal(["ui", "storage", "auth", "reports"], started);
        Assert.Equal(started, states.Keys);
        Assert.All(states.Values, state => Assert.Equal(PluginState.Started, state));
    }

    [Fact]
    public void PluginsShareServicesThroughTheKernelOnly()
    {
        var kernel = KernelWith(
            Plugin("greeter", ["clock"], c => c.Provide(new Greeter($"hello at {c.Lookup<Clock>()?.Now}"))),
            Plugin("clock", [], c => c.Provide(new Clock(42))));
        kernel.Start();
        Assert.Equal(new Greeter("hello at 42"), kernel.Service<Greeter>());
        Assert.Null(kernel.Service<string>());
    }

    [Fact]
    public void AFailingPluginIsIsolatedAndItsDependentsAreSkipped()
    {
        var kernel = KernelWith(
            Plugin("broken", [], c =>
            {
                c.Provide(new Clock(1));
                throw new InvalidOperationException("boom");
            }),
            Plugin("needs-broken", ["broken"]),
            Plugin("indirect", ["needs-broken"]),
            Plugin("fine"));
        var states = kernel.Start();
        Assert.Equal(PluginState.Failed, states["broken"]);
        Assert.Equal(PluginState.Skipped, states["needs-broken"]);
        Assert.Equal(PluginState.Skipped, states["indirect"]);
        Assert.Equal(PluginState.Started, states["fine"]);
        Assert.Equal(["broken", "fine"], started);
        Assert.Null(kernel.Service<Clock>());
    }

    [Fact]
    public void AMissingRequirementSkipsThePlugin()
    {
        var states = KernelWith(Plugin("export", ["pdf"]), Plugin("core")).Start();
        Assert.Equal(PluginState.Skipped, states["export"]);
        Assert.Equal(PluginState.Started, states["core"]);
        Assert.Equal(["core"], started);
    }

    [Fact]
    public void DuplicateIdsAreRefused()
    {
        var kernel = KernelWith(Plugin("a"));
        Assert.ThrowsAny<ArgumentException>(() => kernel.Register(Plugin("a")));
    }

    [Fact]
    public void ACycleIsReportedBeforeAnythingStarts()
    {
        var kernel = KernelWith(Plugin("free"), Plugin("x", ["y"]), Plugin("y", ["x"]));
        Assert.Throws<InvalidOperationException>(() => kernel.Start());
        Assert.Empty(started);
    }

    [Fact]
    public void AServiceCanBeProvidedOnlyOnce()
    {
        var kernel = KernelWith(
            Plugin("c1", [], c => c.Provide(new Clock(1))), Plugin("c2", [], c => c.Provide(new Clock(2))));
        Assert.Equal(PluginState.Failed, kernel.Start()["c2"]);
        Assert.Equal(new Clock(1), kernel.Service<Clock>());
    }
}
