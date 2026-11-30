namespace Dojo;

/// <summary>
/// One way of pricing a parcel: the strategy. A rule that cannot ship a parcel throws
/// <see cref="ArgumentException"/>. Any lambda or method with this shape is a rule.
/// </summary>
public delegate long ShippingRule(Parcel parcel);
