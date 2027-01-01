namespace Dojo;

/// <summary>The new checkout: an orchestrated saga over the inventory, payment and shipping services.</summary>
public sealed class CheckoutSaga(
    Orders orders, SagaStore sagas, IInventory inventory, IPayments payments, IShipping shipping)
{
    public async Task<CheckoutResult> StartAsync(CheckoutRequest request)
    {
        var orderId = orders.Add(request, request.CustomerName, request.CustomerName, OrderStatus.Pending);
        var saga = new Saga(orderId, request);
        sagas.Save(saga);
        return await RunAsync(saga);
    }

    /// <summary>Runs a saga on from the step it was saved at. A finished one only reports its result.</summary>
    public Task<CheckoutResult> ResumeAsync(string sagaId) => RunAsync(sagas.Get(sagaId));

    /// <summary>Resumes every saga that is not finished; a scheduler would call this every minute.</summary>
    public async Task<int> ResumeStuckAsync()
    {
        var stuck = sagas.All().Where(saga => !saga.IsFinished).ToList();
        foreach (var saga in stuck)
        {
            await RunAsync(saga);
        }

        return stuck.Count;
    }

    private async Task<CheckoutResult> RunAsync(Saga saga)
    {
        // Each save stands on its own, so a crash leaves the last saved step.
        while (!saga.IsFinished)
        {
            try
            {
                saga = saga.MoveTo(await RunStepAsync(saga));
            }
            catch (StepFailedException refusal)
            {
                saga = saga.Fail(refusal.Message);
            }

            sagas.Save(saga);
        }

        var order = orders.Find(saga.OrderId)!;
        return new CheckoutResult(order.Id, order.Status, order.Reason, "saga");
    }

    /// <summary>Runs the current step and gives the next one.</summary>
    private async Task<SagaStep> RunStepAsync(Saga saga)
    {
        switch (saga.Step)
        {
            case SagaStep.Reserving:
                await inventory.ReserveAsync(saga.Id, saga.Request.Sku, saga.Request.Quantity);
                return SagaStep.Charging;
            // ... one case for each of the other steps
            case SagaStep.Charging:
                await payments.ChargeAsync(saga.Id, saga.Request.TotalCents);
                return SagaStep.Shipping;
            case SagaStep.Shipping:
                await shipping.ScheduleAsync(saga.Id, saga.Request.Address);
                orders.SetStatus(saga.OrderId, OrderStatus.Confirmed);
                return SagaStep.Done;
            default:
                await CompensateAsync(saga);
                return SagaStep.Compensated;
        }
    }

    /// <summary>Undoes, newest first, the steps before the one that failed. Safe to run again.</summary>
    private async Task CompensateAsync(Saga saga)
    {
        if (saga.FailedAt is SagaStep.Shipping)
        {
            await payments.RefundAsync(saga.Id);
        }

        if (saga.FailedAt is SagaStep.Shipping or SagaStep.Charging)
        {
            await inventory.ReleaseAsync(saga.Id);
        }

        orders.SetStatus(saga.OrderId, OrderStatus.Cancelled, saga.Reason);
    }
}
