using System.Numerics;
using System.Text;

namespace Dojo;

/// <summary>Greedy algorithms that sort on the right key, and tricks that treat integers as sets of bits.</summary>
public static class GreedyBits
{
    /// <summary>The most half-open intervals that do not overlap.</summary>
    public static int MaxNonOverlapping(IReadOnlyCollection<(int Start, int End)> intervals)
    {
        Check(intervals);
        var (count, lastEnd) = (0, int.MinValue);
        foreach (var (start, end) in intervals.OrderBy(interval => interval.End))
        {
            if (start >= lastEnd)
            {
                count++;
                lastEnd = end;
            }
        }
        return count;
    }

    /// <summary>The fewest rooms that hold every half-open meeting.</summary>
    public static int MinRooms(IReadOnlyCollection<(int Start, int End)> meetings)
    {
        Check(meetings);
        int[] ends = [.. meetings.Select(meeting => meeting.End).Order()];
        var rooms = 0; // a new one opens only when no meeting has ended
        var ended = 0;
        foreach (var start in meetings.Select(meeting => meeting.Start).Order())
        {
            if (ends[ended] <= start)
            {
                ended++;
            }
            else
            {
                rooms++;
            }
        }
        return rooms;
    }

    /// <summary>The fewest arrows that burst every closed balloon.</summary>
    public static int MinArrows(IReadOnlyCollection<(int Start, int End)> balloons)
    {
        Check(balloons, closed: true);
        var arrows = 0;
        int? arrow = null;
        foreach (var (start, end) in balloons.OrderBy(balloon => balloon.End))
        {
            if (arrow is null || start > arrow)
            {
                arrows++;
                arrow = end;
            }
        }
        return arrows;
    }

    /// <summary>The smallest number left after removing exactly k digits.</summary>
    public static string RemoveKDigits(string number, int k)
    {
        ArgumentNullException.ThrowIfNull(number);
        ArgumentOutOfRangeException.ThrowIfNegative(k);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(k, number.Length);
        if (!number.All(char.IsAsciiDigit))
        {
            throw new ArgumentException("not a number", nameof(number));
        }
        var kept = new StringBuilder();
        var left = k;
        foreach (var digit in number)
        {
            while (left > 0 && kept.Length > 0 && kept[^1] > digit)
            {
                kept.Length--;
                left--;
            }
            kept.Append(digit);
        }
        var smallest = kept.ToString(0, number.Length - k).TrimStart('0');
        return smallest == "" ? "0" : smallest;
    }

    /// <summary>The value that appears once when every other appears twice.</summary>
    public static int SingleNumber(IEnumerable<int> values)
    {
        return values.Aggregate(0, (result, value) => result ^ value);
    }

    /// <summary>The smallest long above x with the same number of 1 bits.</summary>
    public static long NextSameBitCount(long x)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(x);
        var lowest = x & -x; // the lowest 1 bit
        var ripple = unchecked(x + lowest); // carries the lowest block of 1s into the first 0 above it
        if (ripple < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(x), "no larger long has as many 1 bits");
        }
        var ones = ((x ^ ripple) >> 2) / lowest; // the 1s that must move back to the bottom
        return ripple | ones;
    }

    /// <summary>The cheapest way to give n workers one of n jobs each, n at most 16.</summary>
    public static int MinAssignmentCost(int[,] cost)
    {
        ArgumentNullException.ThrowIfNull(cost);
        var n = cost.GetLength(0);
        if (n > 16 || cost.GetLength(1) != n)
        {
            throw new ArgumentException("need a square matrix of at most 16 rows", nameof(cost));
        }
        var best = new int[1 << n]; // per set of jobs that are taken
        Array.Fill(best, int.MaxValue, 1, best.Length - 1);
        for (var mask = 0; mask < best.Length - 1; mask++)
        {
            var worker = BitOperations.PopCount((uint)mask);
            for (var job = 0; job < n; job++)
            {
                var taken = mask | (1 << job);
                if (taken != mask)
                {
                    best[taken] = Math.Min(best[taken], best[mask] + cost[worker, job]);
                }
            }
        }
        return best[^1];
    }

    private static void Check(IReadOnlyCollection<(int Start, int End)> intervals, bool closed = false)
    {
        ArgumentNullException.ThrowIfNull(intervals);
        foreach (var (start, end) in intervals)
        {
            if (start > end || (start == end && !closed))
            {
                throw new ArgumentException($"bad interval ({start}, {end})");
            }
        }
    }
}
