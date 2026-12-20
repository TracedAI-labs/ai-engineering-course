"""Tests for the infra_lab calculators; pure arithmetic, no torch."""
import pytest

from infra_lab.cost_breakeven import batch_cost, breakeven_turns_per_day, turn_cost
from infra_lab.memory_calc import training_gb, weights_gb


def test_weights_gb_for_7b_model():
    assert weights_gb(7e9, 32) == pytest.approx(28.0)
    assert weights_gb(7e9, 16) == pytest.approx(14.0)
    assert weights_gb(7e9, 4) == pytest.approx(3.5)


def test_training_is_8x_16_bit_inference():
    assert training_gb(7e9) == pytest.approx(112.0)
    assert training_gb(7e9) / weights_gb(7e9, 16) == pytest.approx(8.0)


def test_turn_cost_uncached():
    assert turn_cost("Sonnet 5.5") == pytest.approx(0.0415)
    assert turn_cost("Haiku 5.5") == pytest.approx(0.002075)


def test_turn_cost_warm_cache_discounts_only_the_prefix():
    assert turn_cost("Sonnet 5.5", cached=True) == pytest.approx(0.0035)
    assert turn_cost("Haiku 5.5", cached=True) == pytest.approx(0.000275)


def test_breakeven_turns_per_day():
    assert breakeven_turns_per_day(4.89, 0.0415) == pytest.approx(4.89 * 24 / 0.0415)
    assert breakeven_turns_per_day(5.0, 0.01) == pytest.approx(12_000)


def test_batch_is_half_the_standard_price():
    assert batch_cost("Sonnet 5.5", 10_000) == pytest.approx(207.50)
    assert batch_cost("Sonnet 5.5", 10_000, discount=0) == pytest.approx(415.00)
