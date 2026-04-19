"""Water billing reverse calculator package.

Exposes the forward pricing function and the binary-search solver
that inverts it to recover volume (m^3) from a payment amount (FCFA).
"""

from .forward import compute_bill_from_volume
from .solver import solve_volume_binary
from .menage import compute_menage
from .societe import compute_societe

__all__ = [
    "compute_bill_from_volume",
    "solve_volume_binary",
    "compute_menage",
    "compute_societe",
]
