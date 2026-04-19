"""Tests for the water billing reverse calculator.

Covers:
    - Under-redevance payments
    - Tranche boundaries for ménage (exact 8, 15, 25 m^3)
    - TVA switch around 50 m^3
    - Forward/reverse consistency for both client types
    - Large société payment
"""

import math

import pytest

from calculator import (
    compute_bill_from_volume,
    compute_menage,
    compute_societe,
    solve_volume_binary,
)
from calculator.constants import REDEVANCE, TVA_RATE
from calculator.utils import get_societe_unit_price


# ---------------------------------------------------------------------------
# Edge: payment under the fixed redevance
# ---------------------------------------------------------------------------

def test_menage_under_redevance_returns_zero_volume():
    r = compute_menage(500, "collectif")
    assert r["volume"] == 0.0
    assert "note" in r


def test_societe_under_redevance_returns_zero_volume():
    r = compute_societe(500, "autonome")
    assert r["volume"] == 0.0
    assert "note" in r


# ---------------------------------------------------------------------------
# Ménage tranche-boundary forward checks (CLAUDE.md effective prices)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "sanitation, expected_eau_plus_assn_at_8",
    [
        # T1 collectif = 248/m^3 -> 8 m^3 = 1984 FCFA (eau + assainissement)
        ("collectif", 8 * 248),
        # T1 autonome = 209/m^3 -> 8 m^3 = 1672 FCFA
        ("autonome",  8 * 209),
    ],
)
def test_menage_t1_boundary(sanitation, expected_eau_plus_assn_at_8):
    r = compute_bill_from_volume(8, "menage", sanitation)
    assert r["eau"] + r["assainissement"] == pytest.approx(expected_eau_plus_assn_at_8)


def test_menage_t2_boundary_15m3_collectif():
    # T1 0..8 @ 248, T2 8..15 (7 m^3) @ 523
    expected = 8 * 248 + 7 * 523
    r = compute_bill_from_volume(15, "menage", "collectif")
    assert r["eau"] + r["assainissement"] == pytest.approx(expected)


def test_menage_t3_boundary_25m3_collectif():
    # T1 + T2 + T3 (10 m^3) @ 723
    expected = 8 * 248 + 7 * 523 + 10 * 723
    r = compute_bill_from_volume(25, "menage", "collectif")
    assert r["eau"] + r["assainissement"] == pytest.approx(expected)


# ---------------------------------------------------------------------------
# TVA switch at 50 m^3 (ménage)
# ---------------------------------------------------------------------------

def test_menage_tva_below_50_excludes_water():
    r = compute_bill_from_volume(49.9, "menage", "collectif")
    expected_tva = TVA_RATE * (r["assainissement"] + REDEVANCE)
    assert r["tva"] == pytest.approx(expected_tva)


def test_menage_tva_above_50_includes_water():
    r = compute_bill_from_volume(50.1, "menage", "collectif")
    expected_tva = TVA_RATE * (r["eau"] + r["assainissement"] + REDEVANCE)
    assert r["tva"] == pytest.approx(expected_tva)


def test_menage_tva_is_discontinuous_at_50():
    below = compute_bill_from_volume(50.0, "menage", "collectif")
    above = compute_bill_from_volume(50.0 + 1e-9, "menage", "collectif")
    # Going from <=50 rule to >50 rule must jump (eau is non-zero).
    assert above["tva"] > below["tva"]


# ---------------------------------------------------------------------------
# Forward/reverse consistency
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("montant", [1_500, 3_000, 10_000, 25_000, 80_000, 250_000])
@pytest.mark.parametrize("sanitation", ["autonome", "collectif"])
def test_menage_forward_of_reverse_matches_input(montant, sanitation):
    r = compute_menage(montant, sanitation)
    # After solving, forward(volume) should reproduce the input payment.
    assert r["total"] == pytest.approx(montant, abs=1.0)


@pytest.mark.parametrize("montant", [1_500, 10_000, 500_000, 10_000_000])
@pytest.mark.parametrize("sanitation", ["autonome", "collectif"])
def test_societe_closed_form_matches_spec(montant, sanitation):
    r = compute_societe(montant, sanitation)
    # CLAUDE.md formula: volume = (montant - 1000) / (1104 + surcharge)
    price = get_societe_unit_price(sanitation)
    expected_volume = (montant - REDEVANCE) / price
    assert r["volume"] == pytest.approx(expected_volume)
    # CLAUDE.md formula: tva = 0.18 * montant_envoye
    assert r["tva"] == pytest.approx(TVA_RATE * montant)


def test_societe_large_payment():
    # 10 million FCFA -> large enterprise scenario, ensure no overflow / blow-up.
    r = compute_societe(10_000_000, "collectif")
    assert r["volume"] > 0
    assert math.isfinite(r["total"])
    # Volume = (10_000_000 - 1000) / (1104 + 90) = 9_999_000 / 1194
    assert r["volume"] == pytest.approx(9_999_000 / 1194)


# ---------------------------------------------------------------------------
# Solver directly (sanity)
# ---------------------------------------------------------------------------

def test_solver_recovers_volume_from_known_bill_menage_collectif():
    # Pick a volume, forward-compute the bill, invert, expect same volume.
    target_volume = 12.5
    fwd = lambda v: compute_bill_from_volume(v, "menage", "collectif")
    bill = fwd(target_volume)["total"]
    recovered = solve_volume_binary(bill, fwd)
    assert recovered == pytest.approx(target_volume, abs=1e-3)


def test_solver_recovers_volume_across_tva_threshold():
    # 60 m^3 is firmly above the 50 m^3 TVA switch.
    target_volume = 60.0
    fwd = lambda v: compute_bill_from_volume(v, "menage", "autonome")
    bill = fwd(target_volume)["total"]
    recovered = solve_volume_binary(bill, fwd)
    assert recovered == pytest.approx(target_volume, abs=1e-3)


# ---------------------------------------------------------------------------
# Exact 1000 FCFA payment (boundary: redevance only)
# ---------------------------------------------------------------------------

def test_menage_exactly_redevance_gives_zero_volume():
    r = compute_menage(REDEVANCE, "collectif")
    # At exactly 1000, volume should be ~0 (payment covers only the fixed fee
    # and some TVA on the redevance itself). Tolerance because the solver may
    # return a tiny positive value.
    assert r["volume"] == pytest.approx(0.0, abs=0.5)
