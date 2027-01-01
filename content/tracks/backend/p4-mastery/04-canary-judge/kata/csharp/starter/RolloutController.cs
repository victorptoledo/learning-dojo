namespace Dojo;

/// <summary>Walks a progressive rollout step by step, driven by the verdicts on the canary.</summary>
public sealed class RolloutController
{
    public RolloutController(IEnumerable<int> steps)
    {
        throw new NotImplementedException("todo check the plan and keep a copy of it");
    }

    /// <summary>How much of the traffic the new release gets.</summary>
    public int Percent => throw new NotImplementedException("todo return the current step, 0 at the start");

    public bool Finished => throw new NotImplementedException("todo say if the rollout is at 100");

    /// <summary>Moves as the verdict says, and returns the new percentage.</summary>
    public int Apply(Verdict verdict)
    {
        throw new NotImplementedException("todo promote, hold or roll back");
    }

    /// <summary>A new release starts from zero.</summary>
    public void Reset()
    {
        throw new NotImplementedException("todo start again from zero");
    }
}
