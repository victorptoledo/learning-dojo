namespace Dojo;

/// <summary>An editable log that answers range questions about the patterns it watches.</summary>
public sealed class LogIndex
{
    /// <summary>The number of lines.</summary>
    public int Lines => throw new NotImplementedException("TODO: lines");

    /// <summary>The text of a line; setting it replaces the line.</summary>
    public string this[int number]
    {
        get => throw new NotImplementedException("TODO: get a line");
        set => throw new NotImplementedException("TODO: replace a line");
    }

    /// <summary>Starts counting a pattern, in the lines already there too.</summary>
    public void Watch(string pattern)
    {
        throw new NotImplementedException("todo watch");
    }

    /// <summary>Adds a line at the end and returns its number, counting from 0.</summary>
    public int Append(string line)
    {
        throw new NotImplementedException("todo append");
    }

    /// <summary>The occurrences of a watched pattern in the lines [from, to).</summary>
    public long Count(string pattern, int from, int to)
    {
        throw new NotImplementedException("todo count");
    }

    /// <summary>The first line at or after from that contains the pattern, or -1.</summary>
    public int FirstLineWith(string pattern, int from)
    {
        throw new NotImplementedException("todo first line with");
    }

    /// <summary>The line of [from, to) with the most occurrences, the first one on ties.</summary>
    public int BusiestLine(string pattern, int from, int to)
    {
        throw new NotImplementedException("todo busiest line");
    }
}
