using Xunit;

namespace Dojo.Tests;

public class AutocompleteTests
{
    [Fact]
    public void The_example_of_the_readme()
    {
        var ac = new Autocomplete();
        ac.Add("card");
        ac.Add("care", 3);
        ac.Add("cat", 5);
        ac.Add("car", 3);
        Assert.Equal(3, ac.CountWithPrefix("car"));
        Assert.Equal(["cat", "car", "care"], ac.Suggest("ca", 3));
        Assert.True(ac.Remove("card"));
        Assert.Equal(5, ac.NodeCount);
    }
}
