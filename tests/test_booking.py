"""Happy path tests for booking.py.

Each test calls one function with a single clear, valid input
and asserts the exact expected output.

Test	                                            Input	                                Expected
Happy Path Tests
test_calculate_total_price_returns_correct_value	$100 a night, 3 nights, 2 guests	    600.0
test_apply_seasonal_discount_applies_january_fifteen_percent	$1000, January	            850.0
test_calculate_tax_returns_france_twenty_percent_tax	$1000, "france"	                    200.0
test_get_price_category_returns_mid_range_for_1000	        $1000	                        "mid-range"
test_format_booking_summary_returns_formatted_summary	"Paris Getaway", France, $1200, 2 guests	the full summary text, checked exactly

Edge Case Tests
Test	What booking.py does now
test_calculate_total_price_raises_value_error_for_zero_nights	Returns 0.0 without raising an error
test_calculate_total_price_raises_value_error_for_zero_guests	Returns 0.0 without raising an error
test_apply_seasonal_discount_raises_value_error_for_month_zero	Crashes with KeyError: 0
test_apply_seasonal_discount_raises_value_error_for_month_thirteen	Crashes with KeyError: 13
test_get_price_category_raises_value_error_for_negative_price	Returns "budget"
test_calculate_tax_raises_value_error_for_unknown_country	Returns 0.0 for "mars"

"""

import pytest

from booking import (
    apply_seasonal_discount,
    calculate_final_price,
    calculate_tax,
    calculate_total_price,
    format_booking_summary,
    get_price_category,
)


def test_calculate_total_price_returns_correct_value() -> None:
    """$100/night x 3 nights x 2 guests should total $600."""
    assert calculate_total_price(100.0, 3, 2) == pytest.approx(600.0)


def test_apply_seasonal_discount_applies_january_fifteen_percent() -> None:
    """January has a 15% discount, so $1000 becomes $850."""
    assert apply_seasonal_discount(1000.0, 1) == pytest.approx(850.0)


def test_calculate_tax_returns_france_twenty_percent_tax() -> None:
    """France has a 20% tax rate, so tax on $1000 is $200."""
    assert calculate_tax(1000.0, "france") == pytest.approx(200.0)


def test_get_price_category_returns_mid_range_for_1000() -> None:
    """A $1000 trip falls in the $500-$2000 mid-range band."""
    assert get_price_category(1000.0) == "mid-range"


def test_format_booking_summary_returns_formatted_summary() -> None:
    """Summary lists trip details and splits $1200 across 2 guests."""
    expected = (
        "Booking Summary\n"
        "  Trip:            Paris Getaway\n"
        "  Destination:     France\n"
        "  Total price:     $1200.00\n"
        "  Guests:          2\n"
        "  Price per person: $600.00"
    )
    summary = format_booking_summary("Paris Getaway", "France", 1200.0, 2)
    assert summary == expected


# --- Edge cases: invalid inputs must raise ValueError -----------------------


def test_calculate_total_price_raises_value_error_for_zero_nights() -> None:
    """A booking with 0 nights is invalid."""
    with pytest.raises(ValueError):
        calculate_total_price(100.0, 0, 2)


def test_calculate_total_price_raises_value_error_for_zero_guests() -> None:
    """A booking with 0 guests is invalid."""
    with pytest.raises(ValueError):
        calculate_total_price(100.0, 3, 0)


def test_apply_seasonal_discount_raises_value_error_for_month_zero() -> None:
    """Month 0 is below the valid 1-12 range."""
    with pytest.raises(ValueError):
        apply_seasonal_discount(1000.0, 0)


def test_apply_seasonal_discount_raises_value_error_for_month_thirteen(
) -> None:
    """Month 13 is above the valid 1-12 range."""
    with pytest.raises(ValueError):
        apply_seasonal_discount(1000.0, 13)


def test_get_price_category_raises_value_error_for_negative_price() -> None:
    """A trip cannot have a negative total price."""
    with pytest.raises(ValueError):
        get_price_category(-100.0)


def test_calculate_tax_raises_value_error_for_unknown_country() -> None:
    """'mars' has no tax rate, so it must not silently return 0."""
    with pytest.raises(ValueError):
        calculate_tax(1000.0, "mars")


# --- calculate_final_price -------------------------------------------------


def test_calculate_final_price_returns_correct_value() -> None:
    """$600 stay, -15% January = $510, +20% France tax = $612."""
    price = calculate_final_price(100.0, 3, 2, 1, "france")
    assert price == pytest.approx(612.0)


def test_calculate_final_price_with_no_discount_month() -> None:
    """July has no discount: $200 x 2 x 1 = $400, +8% USA tax = $432."""
    assert calculate_final_price(200.0, 2, 1, 7, "usa") == pytest.approx(432.0)


def test_calculate_final_price_december_boundary_month() -> None:
    """Month 12 is valid: $500, -10% = $450, +10% Japan tax = $495."""
    price = calculate_final_price(500.0, 1, 1, 12, "japan")
    assert price == pytest.approx(495.0)


def test_calculate_final_price_accepts_mixed_case_country() -> None:
    """Country names are case-insensitive: $1000, July, +10% Australia."""
    assert calculate_final_price(
        1000.0, 1, 1, 7, "Australia"
    ) == pytest.approx(1100.0)


def test_calculate_final_price_zero_base_price_returns_zero() -> None:
    """A free stay costs nothing after discount and tax."""
    assert calculate_final_price(0.0, 3, 2, 1, "france") == pytest.approx(0.0)


@pytest.mark.parametrize(
    "nights, guests, month, country",
    [
        (0, 2, 1, "france"),
        (3, 0, 1, "france"),
        (3, 2, 0, "france"),
        (3, 2, 13, "france"),
        (3, 2, 1, "mars"),
    ],
)
def test_calculate_final_price_raises_value_error_for_invalid_input(
    nights: int, guests: int, month: int, country: str
) -> None:
    """Invalid nights, guests, month or country raise ValueError."""
    with pytest.raises(ValueError):
        calculate_final_price(100.0, nights, guests, month, country)


def test_calculate_total_price_raises_value_error_for_negative_base_price(
) -> None:
    """A negative nightly rate must not produce a negative price."""
    with pytest.raises(ValueError):
        calculate_total_price(-100.0, 3, 2)


def test_calculate_final_price_raises_value_error_for_negative_base_price(
) -> None:
    """The one-step price rejects a negative base price too."""
    with pytest.raises(ValueError):
        calculate_final_price(-100.0, 3, 2, 1, "france")


@pytest.mark.parametrize("month", [1.5, "1", True])
def test_apply_seasonal_discount_raises_value_error_for_non_integer_month(
    month: object,
) -> None:
    """Months must be whole numbers, not floats, strings or booleans."""
    with pytest.raises(ValueError):
        apply_seasonal_discount(1000.0, month)


@pytest.mark.parametrize("nights, guests", [(2.5, 2), (3, 1.5), (True, 2)])
def test_calculate_total_price_raises_value_error_for_non_integer_counts(
    nights: object, guests: object
) -> None:
    """Nights and guests must be whole numbers."""
    with pytest.raises(ValueError):
        calculate_total_price(100.0, nights, guests)


@pytest.mark.parametrize("country", [None, 42])
def test_calculate_tax_raises_value_error_for_non_string_country(
    country: object,
) -> None:
    """A country that is not text raises ValueError, not AttributeError."""
    with pytest.raises(ValueError):
        calculate_tax(1000.0, country)
