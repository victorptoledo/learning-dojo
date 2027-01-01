namespace Dojo;

/// <summary>The new checkout: an orchestrated saga over the inventory, payment and shipping services.</summary>
public sealed class CheckoutSaga(
    Orders orders, SagaStore sagas, IInventory inventory, IPayments payments, IShipping shipping)
{
    private readonly Orders orders = orders;
    private readonly SagaStore sagas = sagas;
    private readonly IInventory inventory = inventory;
    private readonly IPayments payments = payments;
    private readonly IShipping shipping = shipping;

    public Task<CheckoutResult> StartAsync(CheckoutRequest request) =>
        throw new NotImplementedException("todo add the order and its saga, and run it");

    /// <summary>Runs a saga on from the step it was saved at. A finished one only reports its result.</summary>
    public Task<CheckoutResult> ResumeAsync(string sagaId) =>
        throw new NotImplementedException("todo run the saga on");

    /// <summary>Resumes every saga that is not finished; a scheduler would call this every minute.</summary>
    public Task<int> ResumeStuckAsync() =>
        throw new NotImplementedException("todo resume the sagas that are not finished");
}
