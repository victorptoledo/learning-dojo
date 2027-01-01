using Xunit;

namespace Dojo.Tests;

public class DpTests
{
    [Fact]
    public void The_examples_of_the_readme()
    {
        Assert.Equal(6, Dp.GridPaths(new bool[3, 3]));
        Assert.Equal(3, Dp.EditDistance("kitten", "sitting"));
        Assert.Equal(4, Dp.LongestIncreasingSubsequence([10, 9, 2, 5, 3, 7, 101, 18]));
        Assert.Equal(9, Dp.Knapsack([1, 3, 4, 5], [1, 4, 5, 7], 7));
        Assert.Equal(2, Dp.MinCoins([1, 3, 4], 6));
        Assert.True(Dp.WordBreak("applepenapple", new HashSet<string> { "apple", "pen" }));
    }
}
