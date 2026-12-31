using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class ArchitectureTest
{
    [Fact]
    public void Structure_TheLibraryKeepsTheDependencyRule() =>
        Assert.Empty(HexagonalRules.Violations(ClassGraph.Scan("Dojo.Library"), "Dojo.Library"));
}
