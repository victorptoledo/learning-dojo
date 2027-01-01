using Xunit;

namespace Dojo.Tests;

public class BuildPlannerTests
{
    [Fact]
    public void The_example_of_the_readme()
    {
        var plan = new BuildPlanner();
        plan.AddTask("compile", 30);
        plan.AddTask("test", 60, "compile");
        plan.AddTask("docs", 20, "compile");
        plan.AddTask("package", 10, "test", "docs");
        Assert.Equal(["compile", "docs", "test", "package"], plan.Order());
        Assert.Equal(90, plan.EarliestFinish("test"));
        Assert.Equal(100, plan.TotalTime());
        Assert.Equal(["compile", "test", "package"], plan.CriticalPath());
        Assert.Equal(["docs", "package", "test"], plan.AffectedBy("compile"));
        Assert.Null(plan.FindCycle());
    }
}
