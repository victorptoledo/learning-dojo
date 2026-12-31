using System.Runtime.CompilerServices;

namespace Dojo.Tests;

/// <summary>The compiler fills in the path of this file, which leads to the kata's folder.</summary>
public static class KataFolder
{
    public static string PathOf(string file) => Path.Combine(Root(), file);

    private static string Root([CallerFilePath] string thisFile = "") =>
        Path.GetDirectoryName(Path.GetDirectoryName(thisFile))!;
}
