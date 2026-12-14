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
    assert format_booking_summary("Paris Getaway", "France", 1200.0, 2) == expected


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


def test_apply_seasonal_discount_raises_value_error_for_month_thirteen() -> None:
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
