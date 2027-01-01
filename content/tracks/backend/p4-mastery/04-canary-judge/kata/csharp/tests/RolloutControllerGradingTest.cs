using Xunit;

namespace Dojo.Tests;

public sealed class RolloutControllerGradingTest
{
    private static readonly Verdict Promote = new(Decision.Promote, []);
    private static readonly Verdict Hold = new(Decision.Hold, ["not enough traffic"]);
    private static readonly Verdict Rollback = new(Decision.Rollback, ["error rate 9.00% vs 1.00%"]);

    [Fact]
    public void PromotionsWalkTheStepsAndStopAt100()
    {
        var rollout = new RolloutController([1, 5, 25, 50, 100]);
        Assert.Equal(0, rollout.Percent);
        Verdict[] verdicts = [Promote, Promote, Hold, Promote, Promote];
        Assert.Equal([1, 5, 5, 25, 50], verdicts.Select(rollout.Apply).ToArray());
        Assert.False(rollout.Finished);
        Assert.Equal(100, rollout.Apply(Promote));
        Assert.True(rollout.Finished);
        Assert.Equal(100, rollout.Apply(Promote));
    }

    [Fact]
    public void ARollbackGoesToZeroAndBlocksPromotionUntilReset()
    {
        var rollout = new RolloutController([10, 100]);
        rollout.Apply(Promote);
        Assert.Equal(0, rollout.Apply(Rollback));
        Assert.Throws<InvalidOperationException>(() => rollout.Apply(Promote));
        Assert.Equal(0, rollout.Apply(Hold));
        rollout.Reset();
        Assert.Equal(10, rollout.Apply(Promote));
    }

    [Theory]
    [InlineData]
    [InlineData(5, 50)]
    [InlineData(5, 5, 100)]
    [InlineData(50, 10, 100)]
    [InlineData(0, 100)]
    [InlineData(50, 150, 100)]
    [InlineData(-5, 100)]
    public void ThePlanMustMakeSense(params int[] steps) =>
        Assert.ThrowsAny<ArgumentException>(() => new RolloutController(steps));

    [Fact]
    public void TheControllerKeepsItsOwnPlan()
    {
        int[] steps = [50, 100];
        var rollout = new RolloutController(steps);
        steps[0] = 99;
        Assert.Equal(50, rollout.Apply(Promote));
    }
}
