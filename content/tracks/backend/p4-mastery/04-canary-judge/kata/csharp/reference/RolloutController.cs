namespace Dojo;

/// <summary>Walks a progressive rollout step by step, driven by the verdicts on the canary.</summary>
public sealed class RolloutController
{
    private readonly int[] steps;
    private int index = -1;
    private bool rolledBack;

    public RolloutController(IEnumerable<int> steps)
    {
        this.steps = [.. steps];
        var increasing = this.steps.Zip(this.steps.Prepend(0)).All(pair => pair.First > pair.Second);
        if (!increasing || this.steps.LastOrDefault() != 100)
        {
            throw new ArgumentException("the steps must increase from 1 or more up to 100", nameof(steps));
        }
    }

    /// <summary>How much of the traffic the new release gets.</summary>
    public int Percent => index < 0 ? 0 : steps[index];

    public bool Finished => Percent == 100;

    /// <summary>Moves as the verdict says, and returns the new percentage.</summary>
    public int Apply(Verdict verdict)
    {
        switch (verdict.Decision)
        {
            case Decision.Promote when rolledBack:
                throw new InvalidOperationException("rolled back: reset before promoting again");
            case Decision.Promote:
                index = Math.Min(index + 1, steps.Length - 1);
                break;
            case Decision.Rollback:
                index = -1;
                rolledBack = true;
                break;
        }

        return Percent;
    }

    /// <summary>A new release starts from zero.</summary>
    public void Reset()
    {
        index = -1;
        rolledBack = false;
    }
}
