using Dojo.Microkernel;
using Dojo.Mvvm;
using Xunit;

namespace Dojo.Tests;

public class PluginsAndBindingsTest
{
    private sealed record Recorder(string Id, IReadOnlyList<string> Requires, List<string> Order) : IPlugin
    {
        public void Start(IKernelContext context) => Order.Add(Id);
    }

    [Fact]
    public void APluginStartsAfterTheOneItRequires()
    {
        var order = new List<string>();
        var kernel = new Kernel();
        kernel.Register(new Recorder("app", ["db"], order));
        kernel.Register(new Recorder("db", [], order));
        kernel.Start();
        Assert.Equal(["db", "app"], order);
    }

    [Fact]
    public void ASubscriberSeesTheCurrentValueAndChanges()
    {
        var count = new Observable<int>(1);
        var seen = new List<int>();
        count.Subscribe(seen.Add);
        count.Value = 2;
        Assert.Equal([1, 2], seen);
    }
}
