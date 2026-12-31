namespace Dojo;

/// <summary>An editable log that answers range questions about the patterns it watches.</summary>
public sealed class LogIndex
{
    private readonly List<string> lines = [];
    private readonly Dictionary<string, Watched> watches = [];
    private int capacity = 16;

    /// <summary>The number of lines.</summary>
    public int Lines => lines.Count;

    /// <summary>The text of a line; setting it replaces the line.</summary>
    public string this[int number]
    {
        get
        {
            CheckNumber(number);
            return lines[number];
        }
        set
        {
            CheckNumber(number);
            CheckLine(value);
            lines[number] = value;
            Recount(number);
        }
    }

    /// <summary>Starts counting a pattern, in the lines already there too.</summary>
    public void Watch(string pattern)
    {
        ArgumentException.ThrowIfNullOrEmpty(pattern);
        if (!watches.ContainsKey(pattern))
        {
            var matcher = new Matcher(pattern);
            watches[pattern] = new Watched(matcher, new Counts([.. lines.Select(matcher.Count)], capacity));
        }
    }

    /// <summary>Adds a line at the end and returns its number, counting from 0.</summary>
    public int Append(string line)
    {
        CheckLine(line);
        if (lines.Count == capacity)
        {
            capacity *= 2;
            foreach (var watched in watches.Values)
            {
                watched.Counts = watched.Counts.Grown();
            }
        }
        lines.Add(line);
        Recount(lines.Count - 1);
        return lines.Count - 1;
    }

    /// <summary>The occurrences of a watched pattern in the lines [from, to).</summary>
    public long Count(string pattern, int from, int to)
    {
        var counts = CountsOf(pattern);
        CheckRange(from, to);
        return counts.Prefix(to) - counts.Prefix(from);
    }

    /// <summary>The first line at or after from that contains the pattern, or -1.</summary>
    public int FirstLineWith(string pattern, int from)
    {
        var counts = CountsOf(pattern);
        CheckRange(from, lines.Count);
        var line = counts.Reaching(counts.Prefix(from) + 1);
        return line < lines.Count ? line : -1;
    }

    /// <summary>The line of [from, to) with the most occurrences, the first one on ties.</summary>
    public int BusiestLine(string pattern, int from, int to)
    {
        var counts = CountsOf(pattern);
        CheckRange(from, to);
        if (from == to)
        {
            throw new ArgumentException("empty range");
        }
        return counts.ArgMax(from, to);
    }

    private void Recount(int number)
    {
        foreach (var watched in watches.Values)
        {
            watched.Counts.Set(number, watched.Matcher.Count(lines[number]));
        }
    }

    private Counts CountsOf(string pattern) =>
        watches.GetValueOrDefault(pattern)?.Counts ?? throw new ArgumentException($"not watched: \"{pattern}\"");

    private void CheckNumber(int number)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(number);
        ArgumentOutOfRangeException.ThrowIfGreaterThanOrEqual(number, lines.Count);
    }

    private void CheckRange(int from, int to)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(from);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(from, to);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(to, lines.Count);
    }

    private static void CheckLine(string line)
    {
        ArgumentNullException.ThrowIfNull(line);
        if (line.Contains('\n'))
        {
            throw new ArgumentException("a line cannot contain a line break");
        }
    }

    private sealed class Watched(Matcher matcher, Counts counts)
    {
        public Matcher Matcher { get; } = matcher;

        public Counts Counts { get; set; } = counts;
    }

    /// <summary>Counts the occurrences of one pattern, overlapping ones included, with KMP.</summary>
    private sealed class Matcher
    {
        private readonly string pattern;
        private readonly int[] pi;

        public Matcher(string pattern)
        {
            this.pattern = pattern;
            pi = new int[pattern.Length];
            for (int i = 1, k = 0; i < pattern.Length; i++)
            {
                while (k > 0 && pattern[i] != pattern[k])
                {
                    k = pi[k - 1];
                }
                if (pattern[i] == pattern[k])
                {
                    k++;
                }
                pi[i] = k;
            }
        }

        public long Count(string line)
        {
            var (found, k) = (0L, 0);
            foreach (var c in line)
            {
                while (k > 0 && c != pattern[k])
                {
                    k = pi[k - 1];
                }
                if (c == pattern[k])
                {
                    k++;
                }
                if (k == pattern.Length)
                {
                    found++;
                    k = pi[k - 1];
                }
            }
            return found;
        }
    }

    /// <summary>A number per line, with a Fenwick tree of sums and a segment tree of the largest.</summary>
    private sealed class Counts
    {
        private readonly int capacity; // a power of two
        private readonly long[] values;
        private readonly long[] sums;
        private readonly int[] best; // positions, with the leaves at capacity + i

        public Counts(long[] initial, int capacity)
        {
            this.capacity = capacity;
            values = new long[capacity];
            initial.CopyTo(values, 0);
            sums = [0, .. values];
            for (var i = 1; i <= capacity; i++)
            {
                var parent = i + (i & -i);
                if (parent <= capacity)
                {
                    sums[parent] += sums[i];
                }
            }
            best = [.. new int[capacity], .. Enumerable.Range(0, capacity)];
            for (var i = capacity - 1; i > 0; i--)
            {
                best[i] = Better(best[2 * i], best[2 * i + 1]);
            }
        }

        public Counts Grown() => new(values, 2 * capacity);

        public void Set(int line, long value)
        {
            var delta = value - values[line];
            if (delta == 0)
            {
                return;
            }
            values[line] = value;
            for (var i = line + 1; i <= capacity; i += i & -i)
            {
                sums[i] += delta;
            }
            for (var i = (line + capacity) / 2; i > 0; i /= 2)
            {
                best[i] = Better(best[2 * i], best[2 * i + 1]);
            }
        }

        /// <summary>The sum of the first lines.</summary>
        public long Prefix(int lines)
        {
            var sum = 0L;
            for (var i = lines; i > 0; i &= i - 1)
            {
                sum += sums[i];
            }
            return sum;
        }

        /// <summary>The first position whose running total reaches the target, or the capacity.</summary>
        public int Reaching(long target)
        {
            var position = 0;
            for (var step = capacity; step > 0; step /= 2)
            {
                if (position + step <= capacity && sums[position + step] < target)
                {
                    position += step;
                    target -= sums[position];
                }
            }
            return position;
        }

        public int ArgMax(int from, int to)
        {
            var result = from;
            for (var (low, high) = (from + capacity, to + capacity); low < high; low /= 2, high /= 2)
            {
                if (low % 2 == 1)
                {
                    result = Better(result, best[low++]);
                }
                if (high % 2 == 1)
                {
                    result = Better(result, best[--high]);
                }
            }
            return result;
        }

        private int Better(int a, int b) =>
            values[a] == values[b] ? Math.Min(a, b) : values[a] > values[b] ? a : b;
    }
}
