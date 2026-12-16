# booking.py — Trip Booking Calculator
# Core pricing logic for the travel booking platform.

SEASONAL_DISCOUNTS = {
    1: 0.15,   # January  — 15% off (low season)
    2: 0.15,   # February — 15% off
    3: 0.05,   # March    — 5% off
    4: 0.0,    # April    — no discount
    5: 0.0,    # May      — no discount
    6: 0.0,    # June     — no discount
    7: 0.0,    # July     — no discount
    8: 0.0,    # August   — no discount
    9: 0.05,   # September — 5% off (shoulder season)
    10: 0.05,  # October  — 5% off
    11: 0.10,  # November — 10% off
    12: 0.10,  # December — 10% off (pre-Christmas)
}

def _is_whole_number(value: object) -> bool:
    """Check whether a value is a whole number (an int, but not a bool).

    Args:
        value: The value to check.

    Returns:
        True if value is an int and not True/False, otherwise False.
    """
    return isinstance(value, int) and not isinstance(value, bool)


TAX_RATES = {
    "france":    0.20,
    "japan":     0.10,
    "indonesia": 0.11,
    "usa":       0.08,
    "australia": 0.10,
}


def calculate_total_price(base_price: float, nights: int,
                          guests: int) -> float:
    """Calculate total booking price from base nightly rate.

    Args:
        base_price: Nightly rate per person in USD.
        nights: Number of nights to stay.
        guests: Number of guests.

    Returns:
        Total price as a float.

    Raises:
        ValueError: If base_price is negative, or nights or guests is not
            a whole number of at least 1.
    """
    # BUG 1 (hidden): no validation — nights=0 or guests=0 returns 0.0
    # silently - Fixed
    if base_price < 0:
        raise ValueError(f"base_price cannot be negative, got {base_price}")
    if not _is_whole_number(nights) or not _is_whole_number(guests):
        raise ValueError(
            f"nights and guests must be whole numbers, "
            f"got nights={nights!r}, guests={guests!r}"
        )
    if nights <= 0:
        raise ValueError(f"nights must be at least 1, got {nights}")
    if guests <= 0:
        raise ValueError(f"guests must be at least 1, got {guests}")
    return base_price * nights * guests


def apply_seasonal_discount(price: float, month: int) -> float:
    """Apply a seasonal discount to a price based on travel month.

    Args:
        price: Original price in USD.
        month: Month of travel as an integer (1=January, 12=December).

    Returns:
        Discounted price as a float.

    Raises:
        ValueError: If month is not a whole number between 1 and 12
            inclusive.
    """
    # BUG 2 (hidden): no validation — month=0 or month=13 causes KeyError
    # crash - Fixed
    if not _is_whole_number(month):
        raise ValueError(f"month must be a whole number, got {month!r}")
    if not 1 <= month <= 12:
        raise ValueError(f"month must be between 1 and 12, got {month}")
    discount = SEASONAL_DISCOUNTS[month]
    return round(price * (1 - discount), 2)


def calculate_tax(price: float, country: str) -> float:
    """Calculate the tax amount for a given country.

    Args:
        price: Pre-tax price in USD.
        country: Country name in lowercase (e.g. 'france', 'japan').

    Returns:
        Tax amount as a float (not the total — just the tax).

    Raises:
        ValueError: If country is not text or is not in TAX_RATES.
    """
    # BUG 3 (hidden): unknown country returns 0.0 silently — should raise
    # ValueError - Fixed
    if not isinstance(country, str):
        raise ValueError(f"country must be text, got {country!r}")
    key = country.lower()
    if key not in TAX_RATES:
        supported = ", ".join(sorted(TAX_RATES))
        raise ValueError(
            f"no tax rate for country '{country}'; supported: {supported}"
        )
    rate = TAX_RATES[key]
    return round(price * rate, 2)


def get_price_category(total_price: float) -> str:
    """Categorise a trip by total price.

    Args:
        total_price: Final price of the trip in USD.

    Returns:
        'budget' for under $500, 'mid-range' for $500-$2000,
        'luxury' for over $2000.

    Raises:
        ValueError: If total_price is negative.
    """
    # BUG 4 (hidden): negative price is not validated — returns 'budget'
    # silently - Fixed
    if total_price < 0:
        raise ValueError(f"total_price cannot be negative, got {total_price}")
    if total_price < 500:
        return "budget"
    elif total_price <= 2000:
        return "mid-range"
    else:
        return "luxury"


def format_booking_summary(trip_name: str, destination: str,
                            total_price: float, guests: int) -> str:
    """Format a human-readable booking summary string.

    Args:
        trip_name: Name of the trip package.
        destination: Destination country.
        total_price: Final total price including tax.
        guests: Number of guests.

    Returns:
        A formatted multi-line booking summary string.
    """
    price_per_person = total_price / guests
    return (
        f"Booking Summary\n"
        f"  Trip:            {trip_name}\n"
        f"  Destination:     {destination}\n"
        f"  Total price:     ${total_price:.2f}\n"
        f"  Guests:          {guests}\n"
        f"  Price per person: ${price_per_person:.2f}"
    )


def calculate_final_price(base_price: float, nights: int, guests: int,
                          month: int, country: str) -> float:
    """Calculate the complete trip price, with seasonal discount and tax.

    Combines calculate_total_price, apply_seasonal_discount and
    calculate_tax in one step. Tax is charged on the discounted price.

    Args:
        base_price: Nightly rate per person in USD.
        nights: Number of nights to stay.
        guests: Number of guests.
        month: Month of travel as an integer (1=January, 12=December).
        country: Destination country name (case-insensitive, e.g. 'france').

    Returns:
        Final price in USD including discount and tax, rounded to 2 decimals.

    Raises:
        ValueError: If base_price is negative, nights or guests is not a
            whole number of at least 1, month is not a whole number from
            1 to 12, or country is not text or has no tax rate.
    """
    subtotal = calculate_total_price(base_price, nights, guests)
    discounted = apply_seasonal_discount(subtotal, month)
    tax = calculate_tax(discounted, country)
    return round(discounted + tax, 2)
