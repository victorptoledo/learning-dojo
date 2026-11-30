namespace Dojo.Domain;

/// <summary>A business rule that can be named, tested alone and combined with others.</summary>
public interface ISpecification<in T>
{
    bool IsSatisfiedBy(T candidate);
}

public static class Specification
{
    /// <summary>A specification from a plain predicate.</summary>
    public static ISpecification<T> Of<T>(Func<T, bool> predicate) => new Predicate<T>(predicate);

    public static ISpecification<T> And<T>(this ISpecification<T> left, ISpecification<T> right) =>
        Of<T>(candidate => left.IsSatisfiedBy(candidate) && right.IsSatisfiedBy(candidate));

    public static ISpecification<T> Or<T>(this ISpecification<T> left, ISpecification<T> right) =>
        Of<T>(candidate => left.IsSatisfiedBy(candidate) || right.IsSatisfiedBy(candidate));

    public static ISpecification<T> Not<T>(this ISpecification<T> spec) =>
        Of<T>(candidate => !spec.IsSatisfiedBy(candidate));

    private sealed class Predicate<T>(Func<T, bool> test) : ISpecification<T>
    {
        public bool IsSatisfiedBy(T candidate) => test(candidate);
    }
}
