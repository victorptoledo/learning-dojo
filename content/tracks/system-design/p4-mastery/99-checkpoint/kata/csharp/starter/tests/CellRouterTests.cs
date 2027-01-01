using Xunit;

namespace Dojo.Tests;

public class CellRouterTests
{
    private readonly Dictionary<string, FakeCell> fakes = new[] { "c1", "c2", "c3", "c4" }
        .ToDictionary(name => name, name => new FakeCell(name));

    private readonly CellRouter router;

    public CellRouterTests() => router = new CellRouter(
        new CellMap(1, [.. fakes.Keys], 2),
        new FakeControlPlane(),
        fakes.ToDictionary(entry => entry.Key, ICell (entry) => entry.Value));

    [Fact]
    public void A_tenant_is_served_by_the_first_cell_of_its_shard()
    {
        var first = router.ShardOf("acme")[0];
        var response = router.Route(new Request("acme", Priority.Normal, "hello"));
        Assert.Equal(new Response(Outcome.Served, first, $"{first}:hello"), response);
    }

    [Fact]
    public void A_poison_request_only_takes_down_its_own_shard()
    {
        Assert.Equal(new Response(Outcome.Unavailable), router.Route(new Request("evil", Priority.Normal, "poison")));
        Assert.Equal(router.ShardOf("evil").Order(), fakes.Where(entry => entry.Value.Down).Select(entry => entry.Key));
    }

    [Fact]
    public void The_router_keeps_its_map_when_the_control_plane_is_down()
    {
        Assert.False(router.Refresh());
        Assert.Equal(1, router.Map.Version);
    }
}
