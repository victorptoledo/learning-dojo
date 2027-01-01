namespace Dojo.App.Web;

public static class RequestLog
{
    private static readonly List<string> Lines = [];

    public static void Note(string line) => Lines.Add(line);
}
