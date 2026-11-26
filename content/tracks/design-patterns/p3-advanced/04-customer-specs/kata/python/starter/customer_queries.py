"""The same questions for the production database, as SQL. The conditions are written a second
time, and values are glued into the text: a country called x' OR '1'='1 reads every row."""


def active_in_country(country: str) -> str:
    return "SELECT * FROM customers WHERE active = TRUE AND country = '" + country + "'"


def loyal_in_country(country: str, min_orders: int) -> str:
    return (
        "SELECT * FROM customers WHERE active = TRUE AND country = '" + country
        + "' AND orders >= " + str(min_orders)
    )


def dormant() -> str:
    return "SELECT * FROM customers WHERE active = FALSE OR orders < 1"
