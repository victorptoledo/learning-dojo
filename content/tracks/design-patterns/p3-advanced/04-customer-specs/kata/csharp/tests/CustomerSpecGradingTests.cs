using System.Reflection;
using System.Text.RegularExpressions;
using Xunit;
using static Dojo.CustomerSpec;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class CustomerSpecGradingTests
{
    private static readonly Customer Ana = new("ana", "PT", true, 12);
    private static readonly Customer Bo = new("bo", "PT", true, 0);
    private static readonly Customer Cy = new("cy", "ES", true, 3);
    private static readonly Customer Dee = new("dee", "PT", false, 40);
    private static readonly Customer Eva = new("eva", "FR", false, 0);

    private readonly CustomerRepository repository = new([Ana, Bo, Cy, Dee, Eva]);

    private static void SqlIs(string clause, object[] values, CustomerSpec spec)
    {
        var sql = CustomerQueries.Where(spec);
        Assert.Equal(clause, sql.Clause);
        Assert.Equal(values, sql.Params);
    }

    [Fact]
    public void The_old_finders_answer_as_before()
    {
        Assert.Equal([Ana, Bo, Cy], repository.FindActive());
        Assert.Equal([Cy], repository.FindActiveInCountry("ES"));
        Assert.Equal([Ana], repository.FindLoyalInCountry("PT", 1));
        Assert.Equal([Bo, Dee, Eva], repository.FindDormant());
        Assert.Equal(1, repository.CountActiveOutside("PT"));
        Assert.Equal(3, repository.CountActiveOutside("IT"));
    }

    [Fact]
    public void Specs_combine_without_new_finders()
    {
        Assert.Equal([Ana, Cy, Dee], repository.FindAll(new MinOrders(3)));
        Assert.Equal([Dee, Eva], repository.FindAll(!new IsActive()));
        Assert.Equal([Ana, Cy, Dee], repository.FindAll(new InCountry("ES") | new MinOrders(10)));
        Assert.Equal(2, repository.Count(new InCountry("PT") & new MinOrders(10)));
        Assert.Empty(repository.FindAll(new IsActive() & !new IsActive()));
    }

    [Fact]
    public void Combinators_build_plain_records()
    {
        Assert.Equal(new And(new IsActive(), new InCountry("PT")), new IsActive() & new InCountry("PT"));
        Assert.Equal(new Or(new MinOrders(2), new Not(new IsActive())), new MinOrders(2) | !new IsActive());
        Assert.True(new Not(new InCountry("FR")).IsSatisfiedBy(Ana));
    }

    [Fact]
    public void Sql_uses_placeholders_and_keeps_parameter_order()
    {
        SqlIs("active = TRUE", [], new IsActive());
        SqlIs("(active = TRUE AND country = ?)", ["PT"], new IsActive() & new InCountry("PT"));
        SqlIs("((active = TRUE AND country = ?) AND orders >= ?)", ["PT", 10], new IsActive() & new InCountry("PT") & new MinOrders(10));
        SqlIs("(NOT (active = TRUE) OR NOT (orders >= ?))", [1], !new IsActive() | !new MinOrders(1));
        SqlIs("NOT (country = ? OR orders >= ?)", ["ES", 5], !(new InCountry("ES") | new MinOrders(5)));
    }

    [Fact]
    public void Hostile_values_stay_out_of_the_sql_text()
    {
        const string evil = "x' OR '1'='1";
        SqlIs("country = ?", [evil], new InCountry(evil));
    }

    [Fact]
    public void Structure_the_spec_is_a_closed_family_of_records()
    {
        var baseType = typeof(CustomerSpec);
        Assert.True(baseType.IsAbstract && IsRecord(baseType), "CustomerSpec should be an abstract record");
        Assert.All(
            baseType.GetConstructors(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
                .Where(constructor => constructor.GetParameters() is not [{ ParameterType: var only }] || only != baseType),
            constructor => Assert.True(constructor.IsPrivate, "CustomerSpec's constructor should be private"));
        var specs = baseType.Assembly.GetTypes().Where(type => type.IsSubclassOf(baseType)).ToList();
        Assert.Equal(["And", "InCountry", "IsActive", "MinOrders", "Not", "Or"], specs.Select(type => type.Name).Order());
        Assert.All(specs, spec => Assert.True(spec.IsSealed && spec.IsNested && IsRecord(spec), $"{spec.Name} should be a sealed record nested in CustomerSpec"));
        Assert.True(IsRecord(typeof(SqlWhere)), "SqlWhere should be a record");
    }

    [Fact]
    public void Structure_conditions_live_only_in_the_specs()
    {
        var repositoryCode = TypeBody(Code("CustomerRepository.cs"), "CustomerRepository");
        foreach (var forbidden in new[] { @"\.Active\b", @"\.Country\b", @"\.Orders\b", @"\bforeach\b", @"\bfor\s*\(", @"\bif\s*\(" })
        {
            Assert.False(Regex.IsMatch(repositoryCode, forbidden), $"CustomerRepository should express every finder as a spec; found {forbidden}");
        }
        foreach (var file in new[] { "CustomerSpec.cs", "CustomerQueries.cs" })
        {
            var code = Code(file);
            Assert.True(Regex.IsMatch(code, @"\bswitch\b"), $"{file}: use a switch over the specs");
            Assert.False(Regex.IsMatch(code, @"\bis\s+(not\s+)?(IsActive|InCountry|MinOrders|And|Or|Not)\b|GetType\(\)"), $"{file}: use a switch over the specs instead of is checks");
        }
        Assert.DoesNotContain("'", RawSource("CustomerQueries.cs"));
    }
}
