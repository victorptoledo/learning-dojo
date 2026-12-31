using System.Numerics;
using Xunit;

namespace Dojo.Tests;

public class GreedyBitsGradingTests
{
    private const double Seconds = 6;

    private static (int Start, int End)[] RandomIntervals(Random random, int count, int span, int shortest) =>
    [
        .. Enumerable.Range(0, count)
            .Select(_ => random.Next(-span, span))
            .Select(start => (start, start + random.Next(shortest, span / 2))),
    ];

    private static IEnumerable<T[]> Subsets<T>(T[] items) =>
        Enumerable.Range(0, 1 << items.Length)
            .Select(mask => items.Where((_, i) => (mask >> i & 1) == 1).ToArray());

    [Fact]
    public void Max_non_overlapping_matches_brute_force()
    {
        var random = new Random(11);
        for (var round = 0; round < 300; round++)
        {
            var intervals = RandomIntervals(random, random.Next(9), 10, shortest: 1);
            var expected = Subsets(intervals)
                .Where(chosen => chosen.All(a => chosen.Count(b => a.Start < b.End && b.Start < a.End) == 1))
                .Max(chosen => chosen.Length);
            Assert.Equal(expected, GreedyBits.MaxNonOverlapping(intervals));
        }
        Assert.Equal(0, GreedyBits.MaxNonOverlapping([]));
        Assert.Equal(3, GreedyBits.MaxNonOverlapping([(1, 2), (2, 3), (3, 4)]));
        Assert.Equal(2, GreedyBits.MaxNonOverlapping([(int.MinValue, 0), (0, int.MaxValue)]));
    }

    [Fact]
    public void Min_rooms_matches_brute_force()
    {
        var random = new Random(12);
        for (var round = 0; round < 1_000; round++)
        {
            var meetings = RandomIntervals(random, random.Next(12), 15, shortest: 1);
            var expected = meetings
                .Select(m => meetings.Count(other => other.Start <= m.Start && m.Start < other.End))
                .Append(0)
                .Max();
            Assert.Equal(expected, GreedyBits.MinRooms(meetings));
        }
        Assert.Equal(0, GreedyBits.MinRooms([]));
        Assert.Equal(1, GreedyBits.MinRooms([(9, 10), (10, 11), (8, 9)]));
        Assert.Equal(1, GreedyBits.MinRooms([(int.MinValue, 0), (0, int.MaxValue)]));
    }

    [Fact]
    public void Min_arrows_matches_brute_force()
    {
        var random = new Random(13);
        for (var round = 0; round < 300; round++)
        {
            var balloons = RandomIntervals(random, random.Next(9), 10, shortest: 0);
            // an arrow can always move right to the end of a balloon
            var expected = Subsets(balloons.Select(balloon => balloon.End).ToArray())
                .Where(arrows => balloons.All(b => arrows.Any(x => b.Start <= x && x <= b.End)))
                .Min(arrows => arrows.Length);
            Assert.Equal(expected, GreedyBits.MinArrows(balloons));
        }
        Assert.Equal(1, GreedyBits.MinArrows([(1, 2), (2, 3)]));
        Assert.Equal(1, GreedyBits.MinArrows([(4, 4)]));
        Assert.Equal(2, GreedyBits.MinArrows([(int.MinValue, int.MinValue), (int.MaxValue, int.MaxValue)]));
    }

    [Fact]
    public void Remove_k_digits_matches_brute_force()
    {
        var random = new Random(14);
        for (var round = 0; round < 600; round++)
        {
            int[] digits = [.. Enumerable.Range(0, random.Next(1, 10)).Select(_ => random.Next(round % 2 == 0 ? 3 : 10))];
            var k = random.Next(digits.Length + 1);
            var expected = Subsets(digits)
                .Where(kept => kept.Length == digits.Length - k)
                .Min(kept => kept.Aggregate(0, (number, digit) => 10 * number + digit));
            var number = string.Concat(digits);
            Assert.Equal((number, k, $"{expected}"), (number, k, GreedyBits.RemoveKDigits(number, k)));
        }
        Assert.Equal("0", GreedyBits.RemoveKDigits("", 0));
        Assert.Equal("12345", GreedyBits.RemoveKDigits("12345", 0));
        Assert.Equal("0", GreedyBits.RemoveKDigits("100", 1));
    }

    [Fact]
    public void Single_number()
    {
        var random = new Random(15);
        for (var round = 0; round < 300; round++)
        {
            var values = Enumerable.Range(0, random.Next(1, 30)).Select(_ => random.Next(-500, 500)).Distinct().ToList();
            var single = values[0];
            int[] all = [.. values, .. values.Skip(1)];
            random.Shuffle(all);
            Assert.Equal(single, GreedyBits.SingleNumber(all));
        }
        Assert.Equal(int.MinValue, GreedyBits.SingleNumber([7, int.MinValue, 7]));
    }

    [Fact]
    public void Next_same_bit_count()
    {
        for (var x = 1L; x < 5_000; x++)
        {
            var expected = x + 1;
            while (BitOperations.PopCount((ulong)expected) != BitOperations.PopCount((ulong)x))
            {
                expected++;
            }
            Assert.Equal((x, expected), (x, GreedyBits.NextSameBitCount(x)));
        }
        Assert.Equal(0x5FFF_FFFF_FFFF_FFFF, GreedyBits.NextSameBitCount(0x3FFF_FFFF_FFFF_FFFF));
        Assert.Equal(0x4000_0000_0000_0000, GreedyBits.NextSameBitCount(0x2000_0000_0000_0000));
    }

    [Theory]
    [InlineData(long.MaxValue)]
    [InlineData(long.MaxValue - 1)]
    [InlineData(0x4000_0000_0000_0000)]
    [InlineData(0)]
    [InlineData(-8)]
    public void Next_same_bit_count_refuses(long x) =>
        Assert.Throws<ArgumentOutOfRangeException>(() => GreedyBits.NextSameBitCount(x));

    private static int BruteAssignment(int[,] cost, int worker, int[] jobs) =>
        jobs.Length == 0
            ? 0
            : jobs.Min(job => cost[worker, job] + BruteAssignment(cost, worker + 1, [.. jobs.Where(other => other != job)]));

    private static int[,] Matrix(int n, Func<int, int, int> value)
    {
        var matrix = new int[n, n];
        for (var worker = 0; worker < n; worker++)
        {
            for (var job = 0; job < n; job++)
            {
                matrix[worker, job] = value(worker, job);
            }
        }
        return matrix;
    }

    [Fact]
    public void Assignment_matches_brute_force()
    {
        var random = new Random(16);
        for (var round = 0; round < 150; round++)
        {
            var n = random.Next(7);
            var cost = Matrix(n, (_, _) => random.Next(round % 2 == 0 ? 10 : 1_000_001));
            Assert.Equal(BruteAssignment(cost, 0, [.. Enumerable.Range(0, n)]), GreedyBits.MinAssignmentCost(cost));
        }
    }

    [Fact]
    public void Bad_arguments_are_refused()
    {
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.MaxNonOverlapping(null!));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.MaxNonOverlapping([(3, 3)]));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.MinRooms([(5, 1)]));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.MinRooms([(1, 2), (2, 2)]));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.MinArrows([(2, 1)]));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.RemoveKDigits("12a", 1));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.RemoveKDigits("1٣", 1));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.RemoveKDigits("12", 3));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.RemoveKDigits("12", -1));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.RemoveKDigits(null!, 0));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.SingleNumber(null!));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.MinAssignmentCost(new[,] { { 1, 2 } }));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.MinAssignmentCost(new int[17, 17]));
        Assert.ThrowsAny<ArgumentException>(() => GreedyBits.MinAssignmentCost(null!));
    }

    [Fact]
    public void Arguments_are_not_changed()
    {
        (int, int)[] intervals = [(5, 9), (1, 3), (2, 6)];
        GreedyBits.MaxNonOverlapping(intervals);
        GreedyBits.MinRooms(intervals);
        GreedyBits.MinArrows(intervals);
        Assert.Equal([(5, 9), (1, 3), (2, 6)], intervals);
    }

    // ---- scale ----

    [Fact]
    public void Large_intervals_and_digits()
    {
        var random = new Random(17);
        var intervals = RandomIntervals(random, 400_000, 1_000_000_000, shortest: 1);
        var number = string.Concat(Enumerable.Range(0, 400_000).Select(_ => (char)random.Next('0', '9' + 1)));
        var (nines, ones) = (new string('9', 200_000), new string('1', 200_000));
        Limit.Within(Seconds, () =>
        {
            var closed = intervals.Select(interval => (interval.Start, interval.End - 1)).ToArray();
            Assert.Equal(GreedyBits.MinArrows(closed), GreedyBits.MaxNonOverlapping(intervals));
            Assert.True(GreedyBits.MinRooms(intervals) > 40_000);
            Assert.True(GreedyBits.RemoveKDigits(number, 200_000).Length <= 200_000);
            Assert.True(GreedyBits.RemoveKDigits(nines + ones, 200_000) == ones);
        });
    }

    [Fact]
    public void Sixteen_workers_need_a_dp_over_subsets()
    {
        var random = new Random(18);
        var cost = Matrix(16, (_, _) => random.Next(1, 1_000_001));
        Limit.Within(Seconds, () =>
        {
            Assert.Equal(0, GreedyBits.MinAssignmentCost(Matrix(16, (worker, job) => worker == job ? 0 : 1_000_000)));
            // the same matrix with workers and jobs swapped has the same answer
            var swapped = Matrix(16, (worker, job) => cost[job, worker]);
            Assert.Equal(GreedyBits.MinAssignmentCost(swapped), GreedyBits.MinAssignmentCost(cost));
        });
    }
}
