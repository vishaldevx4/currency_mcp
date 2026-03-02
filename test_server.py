"""Tests for the Currency MCP Server."""

import pytest
from server import currency_converter, list_supported_currencies, EXCHANGE_RATES


# ---------------------------------------------------------------------------
# currency_converter tool
# ---------------------------------------------------------------------------

class TestCurrencyConverter:

    def test_usd_to_eur(self):
        result = currency_converter(100, "USD", "EUR")
        assert result["from_currency"] == "USD"
        assert result["to_currency"] == "EUR"
        assert result["amount"] == 100
        assert result["converted_amount"] == round(EXCHANGE_RATES["EUR"], 2) * 100
        assert "rate" in result

    def test_same_currency_returns_same_amount(self):
        result = currency_converter(50, "USD", "USD")
        assert result["converted_amount"] == 50.0

    def test_lowercase_currency_codes_are_accepted(self):
        result = currency_converter(100, "usd", "eur")
        assert result["from_currency"] == "USD"
        assert result["to_currency"] == "EUR"
        assert "error" not in result

    def test_non_usd_base_conversion(self):
        """EUR -> GBP should route through USD correctly."""
        result = currency_converter(100, "EUR", "GBP")
        assert "error" not in result
        expected = round((100 / EXCHANGE_RATES["EUR"]) * EXCHANGE_RATES["GBP"], 2)
        assert result["converted_amount"] == expected

    def test_unsupported_from_currency(self):
        result = currency_converter(100, "XYZ", "USD")
        assert "error" in result
        assert "XYZ" in result["error"]

    def test_unsupported_to_currency(self):
        result = currency_converter(100, "USD", "XYZ")
        assert "error" in result
        assert "XYZ" in result["error"]

    def test_zero_amount(self):
        result = currency_converter(0, "USD", "EUR")
        assert result["converted_amount"] == 0.0

    def test_large_amount(self):
        result = currency_converter(1_000_000, "USD", "JPY")
        assert "error" not in result
        assert result["converted_amount"] > 1_000_000  # JPY is weaker than USD

    def test_response_has_all_keys(self):
        result = currency_converter(100, "USD", "CAD")
        assert set(result.keys()) == {"amount", "from_currency", "to_currency", "converted_amount", "rate"}


# ---------------------------------------------------------------------------
# list_supported_currencies resource
# ---------------------------------------------------------------------------

class TestListSupportedCurrencies:

    def test_returns_supported_currencies_key(self):
        result = list_supported_currencies()
        assert "supported_currencies" in result

    def test_contains_major_currencies(self):
        result = list_supported_currencies()
        for code in ["USD", "EUR", "GBP", "JPY"]:
            assert code in result["supported_currencies"]

    def test_matches_exchange_rates_keys(self):
        result = list_supported_currencies()
        assert set(result["supported_currencies"]) == set(EXCHANGE_RATES.keys())
