"""Binary-search inverse solver: payment (FCFA) -> volume (m^3).

We solve the forward function numerically to handle the TVA discontinuity
and tranche non-linearities cleanly (Rule 1 + Rule 2 from builder_agent.md).
"""

from typing import Callable

from .constants import SOLVER_ITERATIONS, SOLVER_VOL_MAX, SOLVER_VOL_MIN


def solve_volume_binary(
    montant: float,
    compute_bill_fn: Callable[[float], dict],
    low: float = SOLVER_VOL_MIN,
    high: float = SOLVER_VOL_MAX,
    iterations: int = SOLVER_ITERATIONS,
) -> float:
    """Binary-search the volume whose forward-computed total equals `montant`.

    Args:
        montant: target payment amount in FCFA.
        compute_bill_fn: callable taking volume (m^3) -> breakdown dict with 'total'.
        low, high: search bounds for volume (m^3).
        iterations: number of bisection steps (~50-60 is plenty for 1e-12 precision).

    Returns:
        Volume (m^3) such that compute_bill_fn(volume)["total"] ~= montant.
        Returns 0.0 if the target is below the minimum-volume bill (e.g. < redevance).
    """
    # Short-circuit: if the target is <= the bill at volume=0, no consumption fits.
    min_bill = compute_bill_fn(low)["total"]
    if montant <= min_bill:
        return float(low)

    # Ensure the upper bound is actually high enough.
    while compute_bill_fn(high)["total"] < montant:
        high *= 2
        if high > 1e9:  # safety rail
            break

    for _ in range(iterations):
        mid = (low + high) / 2.0
        estimated = compute_bill_fn(mid)["total"]
        if estimated > montant:
            high = mid
        else:
            low = mid

    return (low + high) / 2.0
