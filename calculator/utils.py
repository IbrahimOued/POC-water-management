"""Shared helpers for the calculator package."""

from .constants import (
    MENAGE_PRICES,
    MENAGE_TRANCHE_WIDTHS,
    SANITATION_SURCHARGE,
    SOCIETE_WATER_BASE,
)


def get_menage_prices(type_assainissement: str) -> list[float]:
    """Return the 4-tranche effective price list (FCFA/m^3) for a ménage client."""
    if type_assainissement not in MENAGE_PRICES:
        raise ValueError(
            f"Unknown type_assainissement={type_assainissement!r}; "
            f"expected one of {list(MENAGE_PRICES)}"
        )
    return MENAGE_PRICES[type_assainissement]


def get_sanitation_surcharge(type_assainissement: str) -> float:
    """Return the per-m^3 sanitation surcharge (FCFA/m^3)."""
    if type_assainissement not in SANITATION_SURCHARGE:
        raise ValueError(
            f"Unknown type_assainissement={type_assainissement!r}; "
            f"expected one of {list(SANITATION_SURCHARGE)}"
        )
    return SANITATION_SURCHARGE[type_assainissement]


def get_societe_unit_price(type_assainissement: str) -> float:
    """Return flat société price per m^3 (water base + sanitation surcharge)."""
    return SOCIETE_WATER_BASE + get_sanitation_surcharge(type_assainissement)


def split_volume_into_tranches(volume: float) -> list[float]:
    """Distribute a total volume across ménage tranches (T1..T4).

    Returns a list of 4 non-negative floats summing to `volume`.
    """
    remaining = max(0.0, float(volume))
    allocation = []
    for width in MENAGE_TRANCHE_WIDTHS:
        take = min(remaining, width)
        allocation.append(take)
        remaining -= take
        if remaining <= 0:
            break
    # Pad to 4 entries if we exited early.
    while len(allocation) < 4:
        allocation.append(0.0)
    return allocation
