using Xunit;

namespace Dojo.Tests;

public class SequencesTests
{
    [Fact]
    public void The_examples_of_the_readme()
    {
        Assert.Equal((0, 4), Sequences.PairWithSum([1, 2, 4, 4, 7, 11], 8));
        Assert.Equal(3, Sequences.LongestUniqueRun("abcabcbb"));
        Assert.Equal([4, 2, 4, -1, -1], Sequences.NextGreater([2, 1, 2, 4, 3]));
        Assert.True(Sequences.Balanced("f(a[i]) { return; }"));
        Assert.False(Sequences.Balanced("([)]"));
        Assert.Equal(2, Sequences.CountSubarraysWithSum([1, 1, 1], 2));
        Assert.Equal(2, Sequences.ShortestWindowWithSum([2, 3, 1, 2, 4, 3], 7));
    }
}
