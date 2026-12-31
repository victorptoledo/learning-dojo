using Xunit;

namespace Dojo.Tests;

public class DynamicArrayGradingTests
{
    private static DynamicArray<int> Filled(int count)
    {
        var list = new DynamicArray<int>();
        for (var i = 0; i < count; i++)
        {
            list.Add(i);
        }
        return list;
    }

    [Fact]
    public void Random_operations_match_a_list()
    {
        var random = new Random(7);
        var expected = new List<int>();
        var actual = new DynamicArray<int>();
        for (var step = 0; step < 20_000; step++)
        {
            var op = random.Next(6);
            var i = random.Next(Math.Max(expected.Count, 1));
            if (op <= 1 || expected.Count == 0)
            {
                expected.Add(step);
                actual.Add(step);
            }
            else if (op == 2)
            {
                expected.Insert(i, step);
                actual.Insert(i, step);
            }
            else if (op == 3)
            {
                Assert.Equal(expected[i], actual.RemoveAt(i));
                expected.RemoveAt(i);
            }
            else if (op == 4)
            {
                Assert.Equal(expected[^1], actual.RemoveLast());
                expected.RemoveAt(expected.Count - 1);
            }
            else
            {
                expected[i] = -step;
                actual[i] = -step;
            }
            Assert.Equal(expected.Count, actual.Count);
        }
        Assert.Equal(expected, actual.ToList());
        Assert.Equal(expected, Enumerable.Range(0, expected.Count).Select(i => actual[i]));
    }

    [Fact]
    public void Bad_indexes_and_an_empty_removal_throw()
    {
        var list = new DynamicArray<string?>();
        Assert.Throws<InvalidOperationException>(() => list.RemoveLast());
        Assert.Throws<ArgumentOutOfRangeException>(() => list[0]);
        Assert.Throws<ArgumentOutOfRangeException>(() => list.Insert(1, "x"));
        list.Insert(0, "a");
        Assert.All([1, -1], bad =>
        {
            Assert.Throws<ArgumentOutOfRangeException>(() => list[bad]);
            Assert.Throws<ArgumentOutOfRangeException>(() => list[bad] = "b");
            Assert.Throws<ArgumentOutOfRangeException>(() => list.RemoveAt(bad));
        });
        Assert.Throws<ArgumentOutOfRangeException>(() => list.Insert(-1, "b"));
        list.Add(null);
        Assert.Equal(["a", null], list.ToList());
    }

    [Fact]
    public void The_capacity_grows_geometrically()
    {
        var list = new DynamicArray<int>();
        List<int> capacities = [list.Capacity];
        for (var i = 0; i < 1_000_000; i++)
        {
            list.Add(i);
            if (list.Capacity != capacities[^1])
            {
                capacities.Add(list.Capacity);
            }
        }
        Assert.Equal(Enumerable.Range(0, 19).Select(i => 4 << i), capacities); // doubled until a million fit
    }

    [Fact]
    public void Shrinks_exactly_at_a_quarter_and_never_below_four()
    {
        var list = Filled(64);
        Assert.Equal(64, list.Capacity);
        while (list.Count > 17)
        {
            list.RemoveLast();
        }
        Assert.True(list.Capacity == 64, "17 of 64 is above a quarter");
        list.RemoveLast();
        Assert.True(list.Capacity == 32, "16 of 64 is a quarter");
        while (list.Count > 0)
        {
            list.RemoveAt(0);
        }
        Assert.Equal(4, list.Capacity);
    }

    [Fact]
    public void Adding_and_removing_at_a_boundary_does_not_thrash()
    {
        var list = Filled(1024);
        var changes = 0;
        var last = list.Capacity;
        for (var i = 0; i < 100_000; i++)
        {
            list.Add(i);
            list.RemoveLast();
            changes += list.Capacity == last ? 0 : 1;
            last = list.Capacity;
        }
        Assert.True(changes <= 2, $"the capacity changed {changes} times");
    }

    [Fact]
    public void Millions_of_appends_and_removals_are_fast() => Limit.Within(4, () =>
    {
        var list = Filled(3_000_000);
        for (var i = 0; i < 3_000_000; i++)
        {
            list.RemoveLast();
        }
        Assert.True(list.Count == 0);
    });
}
