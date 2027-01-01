using Xunit;

namespace Dojo.Tests;

public class HeapGradingTests
{
    private const double Seconds = 4;

    [Fact]
    public void Random_operations_match_a_priority_queue()
    {
        var random = new Random(8);
        var expected = new PriorityQueue<int, int>();
        var heap = new MinHeap<int>();
        for (var step = 0; step < 50_000; step++)
        {
            if (random.Next(3) > 0 || expected.Count == 0)
            {
                var value = random.Next(100);
                expected.Enqueue(value, value);
                heap.Add(value);
            }
            else
            {
                Assert.Equal(expected.Dequeue(), heap.Poll());
            }
            Assert.Equal(expected.Count, heap.Count);
            if (expected.Count > 0)
            {
                Assert.Equal(expected.Peek(), heap.Peek());
            }
        }
    }

    [Fact]
    public void An_empty_heap_throws_and_the_comparer_decides_the_order()
    {
        var heap = new MinHeap<string>(Comparer<string>.Create((a, b) => b.Length.CompareTo(a.Length)));
        Assert.Throws<InvalidOperationException>(() => heap.Peek());
        Assert.Throws<InvalidOperationException>(() => heap.Poll());
        heap.Add("a");
        heap.Add("ccc");
        heap.Add("bb");
        Assert.Equal(["ccc", "bb", "a"], [heap.Poll(), heap.Poll(), heap.Poll()]); // the longest first
    }

    [Fact]
    public void Heapify_builds_a_valid_heap_in_linear_comparisons()
    {
        const int Size = 100_000;
        var comparisons = 0;
        var counting = Comparer<int>.Create((a, b) =>
        {
            comparisons++;
            return a.CompareTo(b);
        });
        var heap = MinHeap<int>.Heapify(Enumerable.Range(1, Size).Reverse(), counting);
        Assert.True(comparisons < 3 * Size, $"{comparisons} comparisons to build a heap of {Size}");
        Assert.Equal(Size, heap.Count);
        Assert.Equal(Enumerable.Range(1, 1_000), Enumerable.Range(1, 1_000).Select(_ => heap.Poll()));
        Assert.Equal(0, MinHeap<int>.Heapify([]).Count);
    }

    [Fact]
    public void A_million_adds_and_polls_are_fast()
    {
        var random = new Random(9);
        int[] values = [.. Enumerable.Range(0, 1_000_000).Select(_ => random.Next())];
        Limit.Within(Seconds, () =>
        {
            var heap = new MinHeap<int>();
            foreach (var value in values)
            {
                heap.Add(value);
            }
            var previous = -1;
            while (heap.Count > 0)
            {
                var next = heap.Poll();
                Assert.True(previous <= next, "ascending order");
                previous = next;
            }
        });
    }

    [Fact]
    public void The_largest_values_come_largest_first()
    {
        var random = new Random(10);
        for (var round = 0; round < 300; round++)
        {
            int[] values = [.. Enumerable.Range(0, random.Next(20)).Select(_ => random.Next(-50, 50))];
            int[] before = [.. values];
            var k = random.Next(25);
            Assert.Equal(values.OrderDescending().Take(k), Heaps.Largest(values, k));
            Assert.Equal(before, values);
        }
        int[] big = [.. Enumerable.Range(0, 3_000_000).Select(_ => random.Next())];
        Limit.Within(Seconds, () => Assert.Equal(10, Heaps.Largest(big, 10).Length));
    }

    [Fact]
    public void Merge_sorted_merges_everything()
    {
        var random = new Random(12);
        List<int[]> arrays = [[]];
        for (var i = 0; i < 2_000; i++)
        {
            arrays.Add([.. Enumerable.Range(0, random.Next(400)).Select(_ => random.Next(-1_000, 1_000)).Order()]);
        }
        int[] expected = [.. arrays.SelectMany(array => array).Order()];
        Limit.Within(Seconds, () => Assert.Equal(expected, Heaps.MergeSorted(arrays)));
        Assert.Empty(Heaps.MergeSorted([]));
    }
}
