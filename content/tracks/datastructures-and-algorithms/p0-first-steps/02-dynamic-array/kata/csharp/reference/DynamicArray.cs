using System.Collections;

namespace Dojo;

/// <summary>A growable array backed by a T[]: doubles when full, halves at a quarter full.</summary>
public sealed class DynamicArray<T> : IEnumerable<T>
{
    private const int MinCapacity = 4;

    private T[] slots = new T[MinCapacity];

    /// <summary>The number of elements.</summary>
    public int Count { get; private set; }

    /// <summary>The number of slots, used or not.</summary>
    public int Capacity => slots.Length;

    public T this[int index]
    {
        get
        {
            CheckIndex(index, Count);
            return slots[index];
        }
        set
        {
            CheckIndex(index, Count);
            slots[index] = value;
        }
    }

    /// <summary>Adds a value at the end.</summary>
    public void Add(T value)
    {
        Insert(Count, value);
    }

    /// <summary>Adds a value before the element at index, and shifts the rest right.</summary>
    public void Insert(int index, T value)
    {
        CheckIndex(index, Count + 1);
        if (Count == slots.Length)
        {
            Array.Resize(ref slots, slots.Length * 2);
        }
        Array.Copy(slots, index, slots, index + 1, Count - index);
        slots[index] = value;
        Count++;
    }

    /// <summary>Removes and returns the element at index, and shifts the rest left.</summary>
    public T RemoveAt(int index)
    {
        var old = this[index];
        Count--;
        Array.Copy(slots, index + 1, slots, index, Count - index);
        slots[Count] = default!; // do not keep the object alive
        if (slots.Length > MinCapacity && Count <= slots.Length / 4)
        {
            Array.Resize(ref slots, slots.Length / 2);
        }
        return old;
    }

    /// <summary>Removes and returns the last element.</summary>
    public T RemoveLast()
    {
        return Count > 0 ? RemoveAt(Count - 1) : throw new InvalidOperationException("the array is empty");
    }

    public IEnumerator<T> GetEnumerator()
    {
        for (var i = 0; i < Count; i++)
        {
            yield return slots[i];
        }
    }

    IEnumerator IEnumerable.GetEnumerator() => GetEnumerator();

    private static void CheckIndex(int index, int end)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(index);
        ArgumentOutOfRangeException.ThrowIfGreaterThanOrEqual(index, end);
    }
}
