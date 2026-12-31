using Xunit;

namespace Dojo.Tests;

public class GreedyBitsTests
{
    [Fact]
    public void Intervals()
    {
        Assert.Equal(2, GreedyBits.MaxNonOverlapping([(1, 3), (2, 4), (3, 5)]));
        Assert.Equal(2, GreedyBits.MinRooms([(0, 30), (5, 10), (15, 20)]));
        Assert.Equal(2, GreedyBits.MinArrows([(10, 16), (2, 8), (1, 6), (7, 12)]));
    }

    [Theory]
    [InlineData("1432219", 3, "1219")]
    [InlineData("10200", 1, "200")]
    [InlineData("10", 2, "0")]
    public void Digits(string number, int k, string expected) =>
        Assert.Equal(expected, GreedyBits.RemoveKDigits(number, k));

    [Fact]
    public void Bits()
    {
        Assert.Equal(4, GreedyBits.SingleNumber([4, 1, 2, 1, 2]));
        Assert.Equal(9, GreedyBits.NextSameBitCount(6));
        Assert.Equal(9, GreedyBits.MinAssignmentCost(new[,] { { 9, 2, 7 }, { 6, 4, 3 }, { 5, 8, 1 } }));
    }
}
