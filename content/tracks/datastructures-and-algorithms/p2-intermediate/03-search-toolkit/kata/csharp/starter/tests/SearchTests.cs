using Xunit;

namespace Dojo.Tests;

public class SearchTests
{
    [Fact]
    public void The_examples_of_the_readme()
    {
        Assert.Equal(1, Search.LowerBound([1, 3, 3, 3, 8], 3));
        Assert.Equal(3, Search.SearchRotated([30, 40, 50, 10, 20], 10));
        Assert.Equal(6, Search.MinShipCapacity([3, 2, 2, 4, 1, 4], 3));
        Assert.Equal(3, Search.KthSmallest([5, 1, 3, 2, 4], 3));
        Assert.Equal(3, Search.CountInversions([2, 4, 1, 3, 5]));
        int[][] expected = [[2, 2, 2, 2], [2, 3, 3], [3, 5]];
        Assert.Equal(expected, Search.CombinationSum([2, 3, 5], 8));
    }
}
