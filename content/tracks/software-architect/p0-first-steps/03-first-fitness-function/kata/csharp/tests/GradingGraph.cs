using System.Reflection;
using System.Reflection.Emit;

namespace Dojo.Tests;

/// <summary>
/// Reads the compiled classes of a namespace, and the types each one uses, by reflection over the
/// assembly and its IL. It plays the part NetArchTest or ArchUnitNET plays in a real project: a
/// using directive alone is nothing, but a base type, a field, a parameter, a generic argument, a
/// `var` and a static call all count.
///
/// Two things it cannot see, like every tool that reads compiled code: constants (they are copied
/// into the caller) and what is only in comments. Nested types are folded into their outermost
/// type. Every use of the console, the system clock or the environment (`Console`,
/// `DateTime.Now`, `TimeProvider.System`, `Environment`) shows up as one extra name: `ambient`.
///
/// The grading tests use this copy, whatever happens to the one in Fitness.
/// </summary>
public static class GradingGraph
{
    private const BindingFlags All = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance
        | BindingFlags.Static | BindingFlags.DeclaredOnly;

    private static readonly Dictionary<short, OpCode> OpCodesByValue = typeof(OpCodes)
        .GetFields(BindingFlags.Public | BindingFlags.Static)
        .Select(field => (OpCode)field.GetValue(null)!)
        .ToDictionary(code => code.Value);

    /// <summary>Every type under the namespace <paramref name="root"/>, mapped to the types it uses, itself excluded.</summary>
    public static IReadOnlyDictionary<string, IReadOnlySet<string>> Scan(string root)
    {
        var graph = new SortedDictionary<string, SortedSet<string>>(StringComparer.Ordinal);
        foreach (var type in TypesIn(root))
        {
            var name = NameOf(type);
            if (!graph.TryGetValue(name, out var uses))
            {
                graph[name] = uses = new SortedSet<string>(StringComparer.Ordinal);
            }

            Collect(type, uses);
            uses.Remove(name);
        }

        return graph.ToDictionary(entry => entry.Key, entry => (IReadOnlySet<string>)entry.Value);
    }

    /// <summary>The interfaces and abstract classes under <paramref name="root"/> (static classes are not abstract).</summary>
    public static IReadOnlySet<string> AbstractTypes(string root) =>
        TypesIn(root).Where(type => type.DeclaringType is null && type is { IsAbstract: true, IsSealed: false }).Select(NameOf).ToHashSet();

    /// <summary>The namespace of a type name: Dojo.Shop.Domain for Dojo.Shop.Domain.Order.</summary>
    public static string NamespaceOf(string typeName) =>
        typeName.Contains('.') ? typeName[..typeName.LastIndexOf('.')] : "";

    /// <summary>Every scanned namespace, mapped to the other scanned namespaces its types use.</summary>
    public static IReadOnlyDictionary<string, IReadOnlySet<string>> NamespaceDependencies(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph) =>
        graph.GroupBy(entry => NamespaceOf(entry.Key)).ToDictionary(
            group => group.Key,
            group => (IReadOnlySet<string>)group
                .SelectMany(entry => entry.Value)
                .Where(graph.ContainsKey)
                .Select(NamespaceOf)
                .Where(name => name != group.Key)
                .ToHashSet());

    private static IEnumerable<Type> TypesIn(string root) =>
        typeof(GradingGraph).Assembly.GetTypes().Where(type =>
            type.Namespace is { } name && (name == root || name.StartsWith(root + ".", StringComparison.Ordinal)));

    private static string NameOf(Type type)
    {
        while (type.DeclaringType is { } outer)
        {
            type = outer;
        }

        return type.FullName!.Split('`')[0];
    }

    private static void Collect(Type type, SortedSet<string> uses)
    {
        Add(type.BaseType, uses);
        Array.ForEach(type.GetInterfaces(), used => Add(used, uses));
        Array.ForEach(type.GetFields(All), field => Add(field.FieldType, uses));
        foreach (var method in type.GetMembers(All).OfType<MethodBase>())
        {
            Add((method as MethodInfo)?.ReturnType, uses);
            Array.ForEach(method.GetParameters(), parameter => Add(parameter.ParameterType, uses));
            if (method.GetMethodBody() is { } body)
            {
                foreach (var local in body.LocalVariables)
                {
                    Add(local.LocalType, uses);
                }

                CollectInstructions(method, body.GetILAsByteArray()!, uses);
            }
        }
    }

    private static void CollectInstructions(MethodBase method, byte[] il, SortedSet<string> uses)
    {
        var typeArguments = method.DeclaringType!.GetGenericArguments();
        var methodArguments = method.IsGenericMethod ? method.GetGenericArguments() : [];
        for (var at = 0; at < il.Length;)
        {
            var code = il[at] == 0xFE ? OpCodesByValue[(short)(0xFE00 | il[at + 1])] : OpCodesByValue[il[at]];
            at += code.Size;
            switch (code.OperandType)
            {
                case OperandType.InlineMethod or OperandType.InlineField or OperandType.InlineType or OperandType.InlineTok:
                    AddMember(method.Module.ResolveMember(BitConverter.ToInt32(il, at), typeArguments, methodArguments)!, uses);
                    at += 4;
                    break;
                case OperandType.InlineSwitch:
                    at += 4 + 4 * BitConverter.ToInt32(il, at);
                    break;
                case OperandType.InlineI8 or OperandType.InlineR:
                    at += 8;
                    break;
                case OperandType.InlineNone:
                    break;
                case OperandType.InlineVar:
                    at += 2;
                    break;
                case OperandType.ShortInlineBrTarget or OperandType.ShortInlineI or OperandType.ShortInlineVar:
                    at += 1;
                    break;
                default:
                    at += 4;
                    break;
            }
        }
    }

    private static void AddMember(MemberInfo member, SortedSet<string> uses)
    {
        Add(member as Type ?? member.DeclaringType, uses);
        if (member is MethodBase method)
        {
            Add((method as MethodInfo)?.ReturnType, uses);
            Array.ForEach(method.GetParameters(), parameter => Add(parameter.ParameterType, uses));
            if (method.IsGenericMethod)
            {
                Array.ForEach(method.GetGenericArguments(), used => Add(used, uses));
            }
        }

        var owner = member.DeclaringType;
        if (owner == typeof(Console) || owner == typeof(Environment)
            || owner == typeof(TimeProvider) && member.Name == "get_System"
            || (owner == typeof(DateTime) || owner == typeof(DateTimeOffset)) && member.Name is "get_Now" or "get_UtcNow" or "get_Today")
        {
            uses.Add("ambient");
        }
    }

    private static void Add(Type? type, SortedSet<string> uses)
    {
        if (type is null || type.IsGenericParameter)
        {
            return;
        }

        if (type.HasElementType)
        {
            Add(type.GetElementType(), uses);
            return;
        }

        Array.ForEach(type.GetGenericArguments(), used => Add(used, uses));
        uses.Add(NameOf(type));
    }
}
