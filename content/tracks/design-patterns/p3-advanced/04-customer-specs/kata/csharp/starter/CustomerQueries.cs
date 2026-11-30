namespace Dojo;

/// <summary>
/// The same questions for the production database, as SQL. The conditions are written a second
/// time, and values are glued into the text: a country called x' OR '1'='1 reads every row.
/// </summary>
public static class CustomerQueries
{
    public static string ActiveInCountry(string country) =>
        "SELECT * FROM customers WHERE active = TRUE AND country = '" + country + "'";

    public static string LoyalInCountry(string country, int minOrders) =>
        "SELECT * FROM customers WHERE active = TRUE AND country = '" + country + "' AND orders >= " + minOrders;

    public static string Dormant() => "SELECT * FROM customers WHERE active = FALSE OR orders < 1";
}
