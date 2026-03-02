from fastmcp import FastMCP
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

mcp = FastMCP("Currency MCP Server")

# Hardcoded rates relative to USD (for local learning — swap with a live API in production)
EXCHANGE_RATES: dict[str, float] = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 149.50,
    "CAD": 1.36,
    "AUD": 1.53,
    "INR": 83.10,
    "MXN": 17.15,
}


@mcp.tool()
def currency_converter(
    amount: float,
    from_currency: str = "USD",
    to_currency: str = "EUR",
) -> dict:
    """Converts an amount from one currency to another using fixed exchange rates.

    Args:
        amount: The amount to convert.
        from_currency: The source currency code (e.g. USD).
        to_currency: The target currency code (e.g. EUR).

    Returns:
        A dict with the converted amount and currency codes.
    """
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()

    if from_currency not in EXCHANGE_RATES:
        return {"error": f"Unsupported currency: {from_currency}"}
    if to_currency not in EXCHANGE_RATES:
        return {"error": f"Unsupported currency: {to_currency}"}

    # Convert via USD as base
    amount_in_usd = amount / EXCHANGE_RATES[from_currency]
    converted_amount = round(amount_in_usd * EXCHANGE_RATES[to_currency], 2)

    logger.info(f"Converted {amount} {from_currency} -> {converted_amount} {to_currency}")
    return {
        "amount": amount,
        "from_currency": from_currency,
        "to_currency": to_currency,
        "converted_amount": converted_amount,
        "rate": round(EXCHANGE_RATES[to_currency] / EXCHANGE_RATES[from_currency], 6),
    }


@mcp.resource("currencies://supported")
def list_supported_currencies() -> dict:
    """Returns all supported currency codes."""
    return {"supported_currencies": list(EXCHANGE_RATES.keys())}


if __name__ == "__main__":
    mcp.run()
