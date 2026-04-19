"""Société-specific orchestration: payment -> volume + breakdown.

Per CLAUDE.md société formula:
    price_m3 = 1104 + assainissement
    volume   = (montant_envoye - 1000) / price_m3
    tva      = 0.18 * montant_envoye

We expose the closed-form result directly, but ALSO verify it against the
generic forward+solver path for consistency in tests.
"""

from .constants import REDEVANCE, TVA_RATE
from .forward import compute_bill_from_volume
from .utils import get_societe_unit_price


def compute_societe(montant_envoye: float, type_assainissement: str) -> dict:
    """Given a société payment, return volume + full breakdown.

    Uses the closed-form CLAUDE.md formula for the volume, then reuses the
    forward function to produce a consistent breakdown (eau / assainissement /
    tva / redevance / total).
    """
    if montant_envoye < REDEVANCE:
        breakdown = compute_bill_from_volume(0.0, "societe", type_assainissement)
        breakdown["montant_envoye"] = float(montant_envoye)
        breakdown["note"] = (
            f"Montant inférieur à la redevance fixe de {REDEVANCE} FCFA — "
            f"aucune consommation calculable."
        )
        return breakdown

    price_m3 = get_societe_unit_price(type_assainissement)
    volume = (montant_envoye - REDEVANCE) / price_m3

    breakdown = compute_bill_from_volume(volume, "societe", type_assainissement)
    # Re-derive TVA using the CLAUDE.md closed form (tva = 0.18 * montant_envoye)
    # to keep the UI display honest to the spec. The forward function yields an
    # equivalent result up to rounding; we reconcile here.
    breakdown["tva"] = TVA_RATE * montant_envoye
    breakdown["total"] = (
        breakdown["eau"]
        + breakdown["assainissement"]
        + breakdown["tva"]
        + breakdown["redevance"]
    )
    breakdown["montant_envoye"] = float(montant_envoye)
    return breakdown
