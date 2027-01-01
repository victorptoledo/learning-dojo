using System.Collections;

namespace Dojo;

/// <summary>A growable array backed by a T[]: doubles when full, halves at a quarter full.</summary>
public sealed class DynamicArray<T> : IEnumerable<T>
{
    /// <summary>The number of elements.</summary>
    public int Count => throw new NotImplementedException("todo count");

    /// <summary>The number of slots, used or not.</summary>
    public int Capacity => throw new NotImplementedException("todo capacity");

    public T this[int index]
    {
        get => throw new NotImplementedException("todo read an element");
        set => throw new NotImplementedException("todo replace an element");
    }

    /// <summary>Adds a value at the end.</summary>
    public void Add(T value)
    {
        throw new NotImplementedException("todo add");
    }

    /// <summary>Adds a value before the element at index, and shifts the rest right.</summary>
    public void Insert(int index, T value)
    {
        throw new NotImplementedException("todo insert");
    }

    /// <summary>Removes and returns the element at index, and shifts the rest left.</summary>
    public T RemoveAt(int index)
    {
        throw new NotImplementedException("todo remove at");
    }

    /// <summary>Removes and returns the last element.</summary>
    public T RemoveLast()
    {
        throw new NotImplementedException("todo remove last");
    }

    public IEnumerator<T> GetEnumerator() => throw new NotImplementedException("todo iteration");

    IEnumerator IEnumerable.GetEnumerator() => GetEnumerator();
}
