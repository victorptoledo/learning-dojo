using Xunit;

namespace Dojo.Tests;

public class DynamicArrayTests
{
    [Fact]
    public void Appends_and_reads_back()
    {
        var list = new DynamicArray<string>();
        list.Add("a");
        list.Add("b");
        Assert.True(list.Count == 2);
        Assert.Equal("b", list[1]);
    }

    [Fact]
    public void Doubles_when_full()
    {
        var list = new DynamicArray<int>();
        Assert.Equal(4, list.Capacity);
        for (var i = 0; i < 5; i++)
        {
            list.Add(i);
        }
        Assert.Equal(8, list.Capacity);
    }
}
