"""Forward pricing function: volume (m^3) -> bill breakdown (FCFA).

This is the TRUE CORE of the system. The reverse calculation is simply
a numerical inversion of this function via binary search.

Returned dict keys:
    eau             : water-component cost (FCFA)
    assainissement  : sanitation-component cost (FCFA)
    tva             : value-added tax (FCFA)
    redevance       : fixed service fee (FCFA, always REDEVANCE)
    total           : sum of the four components (FCFA)
    volume          : echoed input (m^3)
"""

from .constants import (
    MENAGE_PRICES,
    REDEVANCE,
    TVA_RATE,
    TVA_VOLUME_THRESHOLD,
)
from .utils import (
    get_menage_prices,
    get_sanitation_surcharge,
    get_societe_unit_price,
    split_volume_into_tranches,
)


def _compute_menage(volume: float, type_assainissement: str) -> dict:
    """Ménage: tiered pricing over 4 tranches.

    The effective price per tranche already bundles sanitation, so we split
    the cost into `eau` (base price * volume) and `assainissement`
    (effective - base) * volume for a clean breakdown.
    """
    volume = max(0.0, float(volume))
    base_prices = MENAGE_PRICES["base"]
    eff_prices = get_menage_prices(type_assainissement)
    tranche_volumes = split_volume_into_tranches(volume)

    eau = 0.0
    assainissement = 0.0
    for v, base, eff in zip(tranche_volumes, base_prices, eff_prices):
        eau += v * base
        assainissement += v * (eff - base)

    # TVA rule: non-linear at 50 m^3 (CLAUDE.md).
    if volume > TVA_VOLUME_THRESHOLD:
        tva = TVA_RATE * (eau + assainissement + REDEVANCE)
    else:
        tva = TVA_RATE * (assainissement + REDEVANCE)

    total = eau + assainissement + tva + REDEVANCE
    return {
        "volume": volume,
        "eau": eau,
        "assainissement": assainissement,
        "tva": tva,
        "redevance": float(REDEVANCE),
        "total": total,
    }


def _compute_societe(volume: float, type_assainissement: str) -> dict:
    """Société: flat pricing.

    Per CLAUDE.md:
        price_m3 = 1104 + assainissement
        tva = 0.18 * montant_envoye
    We invert the TVA rule here for the forward direction:
        montant_envoye = water_cost + sanitation_cost + tva + redevance
        tva = 0.18 * montant_envoye
      => montant_envoye * (1 - 0.18) = water_cost + sanitation_cost + redevance
      => montant_envoye = (water_cost + sanitation_cost + redevance) / 0.82
      => tva = 0.18 * montant_envoye
    """
    volume = max(0.0, float(volume))
    surcharge = get_sanitation_surcharge(type_assainissement)
    eau = volume * 1104.0
    assainissement = volume * surcharge
    pre_tva = eau + assainissement + REDEVANCE
    # tva = TVA_RATE * total, and total = pre_tva + tva  =>  total = pre_tva / (1 - TVA_RATE)
    total = pre_tva / (1.0 - TVA_RATE)
    tva = total - pre_tva
    return {
        "volume": volume,
        "eau": eau,
        "assainissement": assainissement,
        "tva": tva,
        "redevance": float(REDEVANCE),
        "total": total,
    }


def compute_bill_from_volume(
    volume: float,
    type_client: str,
    type_assainissement: str,
) -> dict:
    """Dispatch to the ménage or société forward pricing function.

    Args:
        volume: water consumption in m^3 (>= 0).
        type_client: "menage" or "societe".
        type_assainissement: "autonome" or "collectif".

    Returns:
        Breakdown dict: eau, assainissement, tva, redevance, total, volume.
    """
    if type_client == "menage":
        return _compute_menage(volume, type_assainissement)
    if type_client == "societe":
        return _compute_societe(volume, type_assainissement)
    raise ValueError(
        f"Unknown type_client={type_client!r}; expected 'menage' or 'societe'"
    )
