namespace Dojo;

/// <summary>What is being quoted. Built with <see cref="NewBuilder"/>, so no argument can be passed in the wrong slot.</summary>
public sealed record QuoteRequest
{
    public QuoteRequest(string? customer, string? product, int quantity, long unitCents, bool vip, string? coupon, bool express)
    {
        if (string.IsNullOrWhiteSpace(customer)) throw new ArgumentException("customer is required");
        if (string.IsNullOrWhiteSpace(product)) throw new ArgumentException("product is required");
        if (quantity < 1) throw new ArgumentException("quantity must be at least 1");
        if (unitCents < 0) throw new ArgumentException("unit price cannot be negative");
        (Customer, Product, Quantity, UnitCents, Vip, Coupon, Express) = (customer, product, quantity, unitCents, vip, coupon, express);
    }

    public string Customer { get; }

    public string Product { get; }

    public int Quantity { get; }

    public long UnitCents { get; }

    public bool Vip { get; }

    public string? Coupon { get; }

    public bool Express { get; }

    public static Builder NewBuilder() => new();

    public sealed class Builder
    {
        private string? customer;
        private string? product;
        private int quantity = 1;
        private long unitCents;
        private bool vip;
        private string? coupon;
        private bool express;

        internal Builder()
        {
        }

        public Builder Customer(string value) { customer = value; return this; }

        public Builder Product(string value) { product = value; return this; }

        public Builder Quantity(int value) { quantity = value; return this; }

        public Builder UnitCents(long value) { unitCents = value; return this; }

        public Builder Vip(bool value) { vip = value; return this; }

        public Builder Coupon(string? value) { coupon = value; return this; }

        public Builder Express(bool value) { express = value; return this; }

        public QuoteRequest Build() => new(customer, product, quantity, unitCents, vip, coupon, express);
    }
}
