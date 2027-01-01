namespace Dojo;

/// <summary>Linear-time techniques on arrays and strings.</summary>
public static class Sequences
{
    /// <summary>The outermost pair of indexes whose values sum to the target.</summary>
    public static (int I, int J)? PairWithSum(int[] sorted, int target)
    {
        var (left, right) = (0, sorted.Length - 1);
        while (left < right)
        {
            var sum = (long)sorted[left] + sorted[right];
            if (sum == target)
            {
                return (left, right);
            }
            if (sum < target)
            {
                left++;
            }
            else
            {
                right--;
            }
        }
        return null;
    }

    /// <summary>The length of the longest substring with no repeated character.</summary>
    public static int LongestUniqueRun(string text)
    {
        var lastSeen = new Dictionary<char, int>();
        var (best, start) = (0, 0);
        for (var i = 0; i < text.Length; i++)
        {
            if (lastSeen.TryGetValue(text[i], out var previous))
            {
                start = Math.Max(start, previous + 1);
            }
            lastSeen[text[i]] = i;
            best = Math.Max(best, i - start + 1);
        }
        return best;
    }

    /// <summary>For every index, the first greater value to its right, or -1.</summary>
    public static int[] NextGreater(int[] values)
    {
        var answer = new int[values.Length];
        Array.Fill(answer, -1);
        var waiting = new Stack<int>(); // indexes; their values decrease from bottom to top
        for (var i = 0; i < values.Length; i++)
        {
            while (waiting.TryPeek(out var top) && values[top] < values[i])
            {
                answer[waiting.Pop()] = values[i];
            }
            waiting.Push(i);
        }
        return answer;
    }

    /// <summary>Whether the brackets are balanced and properly nested.</summary>
    public static bool Balanced(string text)
    {
        var expected = new Stack<char>();
        foreach (var c in text)
        {
            switch (c)
            {
                case '(':
                    expected.Push(')');
                    break;
                case '[':
                    expected.Push(']');
                    break;
                case '{':
                    expected.Push('}');
                    break;
                case ')' or ']' or '}' when !expected.TryPop(out var closing) || closing != c:
                    return false;
            }
        }
        return expected.Count == 0;
    }

    /// <summary>How many contiguous, non-empty subarrays sum to exactly k.</summary>
    public static long CountSubarraysWithSum(int[] values, long k)
    {
        var seen = new Dictionary<long, int> { [0] = 1 };
        var (prefix, count) = (0L, 0L);
        foreach (var value in values)
        {
            prefix += value;
            count += seen.GetValueOrDefault(prefix - k);
            seen[prefix] = seen.GetValueOrDefault(prefix) + 1;
        }
        return count;
    }

    /// <summary>The length of the shortest subarray with a sum of at least this, or 0.</summary>
    public static int ShortestWindowWithSum(int[] positives, long atLeast)
    {
        var (best, left, sum) = (int.MaxValue, 0, 0L);
        for (var right = 0; right < positives.Length; right++)
        {
            sum += positives[right];
            while (sum >= atLeast && left <= right)
            {
                best = Math.Min(best, right - left + 1);
                sum -= positives[left++];
            }
        }
        return best == int.MaxValue ? 0 : best;
    }
}
