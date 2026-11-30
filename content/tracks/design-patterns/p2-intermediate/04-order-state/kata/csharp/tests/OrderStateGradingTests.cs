using System.Reflection;
using System.Text.RegularExpressions;
using Xunit;
using static Dojo.OrderState;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class OrderStateGradingTests
{
    private static void Refused(string message, Action transition)
    {
        var error = Assert.Throws<InvalidOperationException>(transition);
        Assert.Equal(message, error.Message);
    }

    [Fact]
    public void Every_illegal_transition_is_refused_with_the_old_message()
    {
        var created = new Order("a", 100);
        Refused("cannot deliver an order that is created", created.Deliver);

        var paid = new Order("b", 100);
        paid.Pay();
        Refused("cannot pay an order that is paid", paid.Pay);
        Refused("cannot deliver an order that is paid", paid.Deliver);

        var shipped = new Order("c", 100);
        shipped.Pay();
        shipped.Ship("T");
        Refused("cannot cancel an order that is shipped", () => shipped.Cancel("late"));
        Refused("cannot pay an order that is shipped", shipped.Pay);

        var delivered = new Order("d", 100);
        delivered.Pay();
        delivered.Ship("T");
        delivered.Deliver();
        Refused("cannot ship an order that is delivered", () => delivered.Ship("T2"));
        Refused("cannot cancel an order that is delivered", () => delivered.Cancel("x"));

        var cancelled = new Order("e", 100);
        cancelled.Cancel("dup");
        Refused("cannot pay an order that is cancelled", cancelled.Pay);
        Refused("cannot cancel an order that is cancelled", () => cancelled.Cancel("again"));
    }

    [Fact]
    public void A_failed_transition_leaves_the_order_as_it_was()
    {
        var order = new Order("f", 500);
        order.Pay();
        Assert.ThrowsAny<ArgumentException>(() => order.Ship(" "));
        Assert.Throws<InvalidOperationException>(order.Deliver);
        Assert.Equal(new Paid(500), order.State);
        Assert.Equal("PAID", order.Status);
    }

    [Fact]
    public void States_carry_only_their_own_data()
    {
        var order = new Order("g", 4200);
        Assert.Equal(new Created(4200), order.State);
        order.Pay();
        order.Ship("TRK-1");
        Assert.Equal(new Shipped("TRK-1"), order.State);
        order.Deliver();
        Assert.Equal([new Created(4200), new Paid(4200), new Shipped("TRK-1"), new Delivered("TRK-1")], order.History);
        Assert.False(order.History is ICollection<OrderState> { IsReadOnly: false }, "History should not be a list callers can change");
    }

    [Fact]
    public void Cancelling_refunds_only_what_was_paid()
    {
        var unpaid = new Order("h", 700);
        unpaid.Cancel("out of stock");
        Assert.Equal(new Cancelled("out of stock", 0), unpaid.State);
        Assert.Equal("h: cancelled (out of stock), refunded 0.00", unpaid.Describe());

        var paid = new Order("i", 705);
        paid.Pay();
        paid.Cancel("fraud");
        Assert.Equal(new Cancelled("fraud", 705), paid.State);
        Assert.Equal("i: cancelled (fraud), refunded 7.05", paid.Describe());
    }

    [Fact]
    public void Transitions_work_on_the_states_alone()
    {
        var state = new Created(300).Pay().Ship("X").Deliver();
        Assert.Equal(new Delivered("X"), state);
        Assert.IsType<Cancelled>(new Paid(1).Cancel("r"));
        Refused("cannot deliver an order that is created", () => new Created(1).Deliver());
        Assert.Equal("delivered", state.Name);
    }

    [Fact]
    public void Structure_the_state_is_a_closed_family_of_records()
    {
        var baseType = typeof(OrderState);
        Assert.True(baseType.IsAbstract && IsRecord(baseType), "OrderState should be an abstract record");
        Assert.All(
            baseType.GetConstructors(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
                // The compiler gives every record a protected copy constructor; the others must be private.
                .Where(constructor => constructor.GetParameters() is not [{ ParameterType: var only }] || only != baseType),
            constructor => Assert.True(constructor.IsPrivate, "OrderState's constructor should be private, so only its nested states derive from it"));
        var states = baseType.Assembly.GetTypes().Where(type => type.IsSubclassOf(baseType)).ToList();
        Assert.Equal(["Cancelled", "Created", "Delivered", "Paid", "Shipped"], states.Select(type => type.Name).Order());
        Assert.All(states, state => Assert.True(state.IsSealed && state.IsNested && IsRecord(state), $"{state.Name} should be a sealed record nested in OrderState"));
    }

    [Fact]
    public void Structure_the_order_holds_a_state_not_a_status_string()
    {
        var fields = InstanceFieldTypes(typeof(Order));
        Assert.Equal(1, fields.Count(field => field == typeof(string)));
        Assert.True(
            fields.All(field => field == typeof(string) || typeof(OrderState).IsAssignableFrom(field) || typeof(IEnumerable<OrderState>).IsAssignableFrom(field)),
            "Order should hold its id and its states (the current one and the history), nothing else");
        var order = TypeBody(Code("Order.cs"), "Order");
        Assert.False(Regex.IsMatch(order, @"\.Equals\(|[!=]=\s*"""), "Order should not compare status strings");
        Assert.False(
            Regex.IsMatch(order, @"\bis\s+(not\s+)?(OrderState\.)?(Created|Paid|Shipped|Delivered|Cancelled)\b|GetType\(\)"),
            "describe the state with a switch expression over its type, not with is checks");
    }
}
