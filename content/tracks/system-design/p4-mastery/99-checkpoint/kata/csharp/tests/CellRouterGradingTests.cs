using Xunit;

namespace Dojo.Tests;

public class CellRouterGradingTests
{
    /// <summary>A router over the cells c1, c2, ... and the fakes behind it.</summary>
    private sealed class World
    {
        public World(int count, int shardSize, int spare = 0)
        {
            Names = [.. Enumerable.Range(1, count + spare).Select(i => $"c{i}")];
            Cells = Names.ToDictionary(name => name, name => new FakeCell(name));
            Router = Build(new CellMap(1, Names[..count], shardSize));
        }

        public string[] Names { get; }

        public Dictionary<string, FakeCell> Cells { get; }

        public FakeControlPlane Control { get; } = new();

        public CellRouter Router { get; }

        public CellRouter Build(CellMap map) =>
            new(map, Control, Cells.ToDictionary(entry => entry.Key, ICell (entry) => entry.Value));

        public Response Send(string tenant, Priority priority = Priority.Normal, string body = "x") =>
            Router.Route(new Request(tenant, priority, body));
    }

    [Fact]
    public void The_initial_map_must_be_valid()
    {
        var world = new World(4, 2);
        CellMap[] bad =
        [
            new(0, world.Names, 2),
            new(1, [], 1),
            new(1, ["c1", "c1"], 1),
            new(1, ["c1", "c9"], 1),
            new(1, world.Names, 0),
            new(1, world.Names, 5),
        ];
        Assert.All(bad, map => Assert.ThrowsAny<ArgumentException>(() => world.Build(map)));
        Assert.Equal(3, world.Build(new CellMap(3, world.Names, 4)).Map.Version);
        Assert.True(world.Control.Calls == 0, "a router starts without the control plane");
    }

    [Fact]
    public void A_shard_is_the_cells_with_the_lowest_score_for_the_tenant()
    {
        var world = new World(8, 3);
        for (var i = 0; i < 200; i++)
        {
            var scores = new SortedDictionary<ulong, string>();
            foreach (var name in world.Names)
            {
                scores[Hashing.Hash64($"tenant-{i}|{name}")] = name;
            }
            Assert.Equal(scores.Values.Take(3), world.Router.ShardOf($"tenant-{i}"));
        }
    }

    [Fact]
    public void A_new_cell_only_takes_tenants_onto_itself()
    {
        var world = new World(8, 2, spare: 1);
        var before = Enumerable.Range(0, 500).Select(i => world.Router.ShardOf($"t{i}")).ToList();
        world.Control.Next = new CellMap(2, world.Names, 2);
        Assert.True(world.Router.Refresh());
        var added = before.SelectMany((old, i) => world.Router.ShardOf($"t{i}").Except(old)).ToList();
        Assert.All(added, cell => Assert.Equal("c9", cell));
        Assert.InRange(added.Count, 51, 179); // about 2 in 9 tenants get the new cell
    }

    [Fact]
    public void Only_a_newer_valid_map_replaces_the_one_in_use()
    {
        var world = new World(4, 2);
        var original = world.Router.Map;
        foreach (var stale in new[] { original, new CellMap(0, ["c1"], 1) })
        {
            world.Control.Next = stale;
            Assert.False(world.Router.Refresh());
        }
        Assert.True(world.Router.RejectedMaps == 0, "old maps are ignored, not counted as rejected");
        CellMap[] bad = [new(5, ["c1", "c7"], 1), new(6, ["c1", "c2"], 3), new(7, [], 1), new(8, ["c2", "c2", "c3"], 1)];
        foreach (var map in bad)
        {
            world.Control.Next = map;
            Assert.False(world.Router.Refresh(), $"version {map.Version}");
        }
        Assert.Equal(4, world.Router.RejectedMaps);
        Assert.Same(original, world.Router.Map); // a bad push must not take the data plane down
        world.Control.Next = new CellMap(9, ["c1", "c2", "c3"], 2);
        Assert.True(world.Router.Refresh());
        Assert.Equal(9, world.Router.Map.Version);
    }

    [Fact]
    public void The_data_plane_does_not_need_the_control_plane()
    {
        var world = new World(6, 2);
        Assert.False(world.Router.Refresh());
        Assert.All(Enumerable.Range(0, 100), i => Assert.Equal(Outcome.Served, world.Send($"t{i}").Outcome));
        world.Router.Probe();
        Assert.True(world.Control.Calls == 1, "routing and probing never call the control plane");
    }

    [Fact]
    public void A_failing_cell_is_skipped_within_the_shard()
    {
        var world = new World(8, 2);
        var shard = world.Router.ShardOf("acme");
        world.Cells[shard[0]].Down = true;
        Assert.Equal(new Response(Outcome.Served, shard[1], $"{shard[1]}:x"), world.Send("acme"));
        world.Cells[shard[1]].Down = true;
        Assert.Equal(new Response(Outcome.Unavailable), world.Send("acme"));
        var called = world.Cells.Where(entry => entry.Value.Handled.Count > 0).Select(entry => entry.Key);
        Assert.Equal(shard.Order(), called); // a request never leaves its tenant's shard
    }

    [Fact]
    public void A_poison_tenant_only_hurts_tenants_with_exactly_its_shard()
    {
        var world = new World(8, 2);
        var evil = world.Router.ShardOf("evil").ToHashSet();
        Assert.Equal(Outcome.Unavailable, world.Send("evil", Priority.Critical, "poison").Outcome);
        world.Router.Probe();
        Assert.Equal(evil.Order(), world.Router.Ejected);
        var unavailable = 0;
        for (var i = 0; i < 1000; i++)
        {
            var response = world.Send($"t{i}");
            if (evil.SetEquals(world.Router.ShardOf($"t{i}")))
            {
                Assert.Equal(Outcome.Unavailable, response.Outcome);
                unavailable++;
            }
            else
            {
                Assert.Equal(Outcome.Served, response.Outcome);
                Assert.DoesNotContain(response.Cell!, evil);
            }
        }
        Assert.InRange(unavailable, 11, 79); // about 1 in 28 tenants share the whole shard
    }

    [Fact]
    public void Ejected_cells_are_not_called_at_all()
    {
        var world = new World(8, 2);
        var shard = world.Router.ShardOf("acme").Select(name => world.Cells[name]).ToList();
        shard.ForEach(cell => cell.FailsPing = true);
        world.Router.Probe();
        Assert.Equal(Outcome.Unavailable, world.Send("acme", Priority.Critical).Outcome);
        Assert.All(shard, cell => Assert.Empty(cell.Handled));
        shard.ForEach(cell => cell.FailsPing = false);
        world.Router.Probe();
        Assert.Empty(world.Router.Ejected); // a cell that is healthy again comes back
        Assert.Equal(Outcome.Served, world.Send("acme").Outcome);
    }

    [Fact]
    public void A_shard_short_of_cells_sheds_batch_work_only()
    {
        var world = new World(8, 2);
        var shard = world.Router.ShardOf("acme");
        world.Cells[shard[0]].FailsPing = true;
        world.Router.Probe();
        Assert.Equal(new Response(Outcome.Shed), world.Send("acme", Priority.Batch));
        Assert.Empty(world.Cells[shard[1]].Handled); // shed work costs the cells nothing
        Assert.Equal(shard[1], world.Send("acme", Priority.Normal).Cell);
        Assert.Equal(shard[1], world.Send("acme", Priority.Critical).Cell);
        var untouched = Enumerable.Range(0, 100).Select(i => $"t{i}")
            .First(tenant => !world.Router.ShardOf(tenant).Contains(shard[0]));
        Assert.Equal(Outcome.Served, world.Send(untouched, Priority.Batch).Outcome);
    }

    [Fact]
    public void When_most_cells_look_sick_the_router_trusts_none_of_the_checks()
    {
        var world = new World(8, 2);
        foreach (var name in world.Names[..5])
        {
            world.Cells[name].FailsPing = true; // the checker is wrong: the cells still serve
        }
        world.Router.Probe();
        Assert.True(world.Router.Panicking);
        Assert.Empty(world.Router.Ejected); // ejecting 5 of 8 cells would overload the other 3
        Assert.Equal(Outcome.Served, world.Send("acme", Priority.Critical).Outcome);
        Assert.Equal(Outcome.Shed, world.Send("acme", Priority.Normal).Outcome);
        Assert.Equal(Outcome.Shed, world.Send("acme", Priority.Batch).Outcome);
        world.Cells["c5"].FailsPing = false;
        world.Router.Probe();
        Assert.False(world.Router.Panicking, "exactly half is still trusted");
        Assert.Equal(["c1", "c2", "c3", "c4"], world.Router.Ejected);
    }

    [Fact]
    public void A_cell_removed_from_the_map_is_no_longer_ejected_or_probed()
    {
        var world = new World(4, 1);
        world.Cells["c3"].FailsPing = true;
        world.Router.Probe();
        Assert.Equal(["c3"], world.Router.Ejected);
        world.Control.Next = new CellMap(2, ["c1", "c2", "c4"], 1);
        Assert.True(world.Router.Refresh());
        Assert.Empty(world.Router.Ejected);
        world.Router.Probe();
        Assert.True(world.Cells["c3"].Pings == 1, "only the cells of the map are checked");
        Assert.All(Enumerable.Range(0, 50), i => Assert.DoesNotContain("c3", world.Router.ShardOf($"t{i}")));
    }

    [Fact]
    public void Two_routers_share_nothing()
    {
        var (first, second) = (new World(4, 1), new World(4, 1));
        first.Cells["c1"].FailsPing = true;
        first.Router.Probe();
        first.Control.Next = new CellMap(2, [], 1);
        first.Router.Refresh();
        Assert.Equal((1, 1), (first.Router.Ejected.Count, first.Router.RejectedMaps));
        Assert.Equal((0, 0), (second.Router.Ejected.Count, second.Router.RejectedMaps));
    }
}
