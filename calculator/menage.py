"""Ménage-specific orchestration: payment -> volume + breakdown."""

from .constants import REDEVANCE
from .forward import compute_bill_from_volume
from .solver import solve_volume_binary


def compute_menage(montant_envoye: float, type_assainissement: str) -> dict:
    """Given a ménage payment, return volume + full breakdown.

    If the payment does not cover the fixed redevance fee, returns a zero bill
    with a note flag.
    """
    if montant_envoye < REDEVANCE:
        breakdown = compute_bill_from_volume(0.0, "menage", type_assainissement)
        breakdown["montant_envoye"] = float(montant_envoye)
        breakdown["note"] = (
            f"Montant inférieur à la redevance fixe de {REDEVANCE} FCFA — "
            f"aucune consommation calculable."
        )
        return breakdown

    def _forward(v: float) -> dict:
        return compute_bill_from_volume(v, "menage", type_assainissement)

    volume = solve_volume_binary(montant_envoye, _forward)
    breakdown = _forward(volume)
    breakdown["montant_envoye"] = float(montant_envoye)
    return breakdown
