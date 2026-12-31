using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class ArchitectureTest
{
    [Fact]
    public void Structure_ModulesTalkOnlyThroughTheirApis() => Assert.Empty(
        ModuleRules.Violations(ClassGraph.Scan("Dojo.Store"), "Dojo.Store", "Catalog", "Orders", "Shipping"));
}
