namespace Dojo;

/// <summary>Binary search, partitioning, merge sort and backtracking. Never modifies its inputs.</summary>
public static class Search
{
    /// <summary>The first index whose value is at least the target.</summary>
    public static int LowerBound(int[] sorted, int target)
    {
        var (lo, hi) = (0, sorted.Length); // the answer is in [lo, hi]
        while (lo < hi)
        {
            var mid = lo + (hi - lo) / 2;
            if (sorted[mid] < target)
            {
                lo = mid + 1;
            }
            else
            {
                hi = mid;
            }
        }
        return lo;
    }

    /// <summary>The index of the target in a rotated ascending array, or -1.</summary>
    public static int SearchRotated(int[] rotated, int target)
    {
        var (lo, hi) = (0, rotated.Length - 1);
        while (lo <= hi)
        {
            var mid = lo + (hi - lo) / 2;
            if (rotated[mid] == target)
            {
                return mid;
            }
            var inLeft = rotated[lo] <= rotated[mid]
                ? rotated[lo] <= target && target < rotated[mid] // the left half is sorted
                : !(rotated[mid] < target && target <= rotated[hi]); // the right half is sorted
            if (inLeft)
            {
                hi = mid - 1;
            }
            else
            {
                lo = mid + 1;
            }
        }
        return -1;
    }

    /// <summary>The smallest capacity that ships everything, in order, within the days.</summary>
    public static int MinShipCapacity(int[] weights, int days)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(days, 1);
        long lo = weights.DefaultIfEmpty(0).Max();
        var hi = weights.Sum(weight => (long)weight);
        while (lo < hi)
        {
            var mid = lo + (hi - lo) / 2;
            if (DaysNeeded(weights, mid) <= days)
            {
                hi = mid;
            }
            else
            {
                lo = mid + 1;
            }
        }
        return (int)lo;
    }

    /// <summary>The k-th smallest value, with k from 1.</summary>
    public static int KthSmallest(int[] values, int k)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(k, 1);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(k, values.Length);
        Span<int> part = values.ToArray();
        while (true)
        {
            var pivot = part[Random.Shared.Next(part.Length)];
            // three-way partition: [0, less) < pivot, [less, greater) == pivot, [greater, ..) > pivot
            var (less, i, greater) = (0, 0, part.Length);
            while (i < greater)
            {
                if (part[i] < pivot)
                {
                    (part[less], part[i]) = (part[i], part[less]);
                    less++;
                    i++;
                }
                else if (part[i] > pivot)
                {
                    greater--;
                    (part[greater], part[i]) = (part[i], part[greater]);
                }
                else
                {
                    i++;
                }
            }
            if (k <= less)
            {
                part = part[..less];
            }
            else if (k > greater)
            {
                part = part[greater..];
                k -= greater;
            }
            else
            {
                return pivot;
            }
        }
    }

    /// <summary>The number of pairs in the wrong order.</summary>
    public static long CountInversions(int[] values)
    {
        return SortAndCount(values.ToArray(), new int[values.Length]);
    }

    /// <summary>Every combination of candidates, with repetition, that sums to the target.</summary>
    public static List<int[]> CombinationSum(int[] candidates, int target)
    {
        int[] sorted = [.. candidates.Order()];
        var found = new List<int[]>();
        var chosen = new List<int>();
        Backtrack(0, target);
        return found;

        void Backtrack(int start, int left)
        {
            if (left == 0)
            {
                found.Add([.. chosen]);
                return;
            }
            for (var i = start; i < sorted.Length && sorted[i] <= left; i++)
            {
                chosen.Add(sorted[i]);
                Backtrack(i, left - sorted[i]); // i, not i + 1: a value can be used again
                chosen.RemoveAt(chosen.Count - 1); // undo the choice
            }
        }
    }

    private static int DaysNeeded(int[] weights, long capacity)
    {
        var (days, load) = (1, 0L);
        foreach (var weight in weights)
        {
            if (load + weight > capacity)
            {
                days++;
                load = 0;
            }
            load += weight;
        }
        return days;
    }

    private static long SortAndCount(Span<int> values, Span<int> buffer)
    {
        if (values.Length < 2)
        {
            return 0;
        }
        var mid = values.Length / 2;
        var left = values[..mid];
        var right = values[mid..];
        var count = SortAndCount(left, buffer[..mid]) + SortAndCount(right, buffer[mid..]);
        var (i, j) = (0, 0);
        for (var k = 0; k < values.Length; k++)
        {
            if (j == right.Length || (i < left.Length && left[i] <= right[j]))
            {
                buffer[k] = left[i++];
            }
            else
            {
                count += left.Length - i; // it jumps over everything left in the left half
                buffer[k] = right[j++];
            }
        }
        buffer.CopyTo(values);
        return count;
    }
}
