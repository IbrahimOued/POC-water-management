"""Pricing constants for the water billing calculator.

The MENAGE_PRICES table below is the AUTHORITATIVE source — it comes
straight from CLAUDE.md's "effective price per m^3" table and already
has sanitation baked in (per Rule 3: sanitation is part of unit price).

Base column is kept only for reference; the solver uses autonome/collectif.

For société we follow builder_agent.md's rule: price_m3 = 1104 + assainissement
where assainissement is 21 (autonome) or 90 (collectif).
"""

# Fixed service fee deducted from every payment (FCFA).
REDEVANCE = 1000

# TVA rate.
TVA_RATE = 0.18

# Volume threshold (m^3) above which TVA applies to water + sanitation + redevance
# instead of just sanitation + redevance.
TVA_VOLUME_THRESHOLD = 50

# Ménage tranche upper bounds (m^3). Tranches are:
#   T1: 0  .. 8
#   T2: 8  .. 15   (next 7)
#   T3: 15 .. 25   (next 10)
#   T4: 25 and beyond
MENAGE_TRANCHE_WIDTHS = [8, 7, 10, float("inf")]

# Effective price per m^3 (water + sanitation bundled), from CLAUDE.md.
# Index 0 = T1, 1 = T2, 2 = T3, 3 = T4.
MENAGE_PRICES = {
    "base":      [188,  463,  663,  1104],
    "autonome":  [209,  484,  684,  1125],
    "collectif": [248,  523,  723,  1164],
}

# Sanitation surcharge per m^3, applied on top of the 1104 base for société.
SANITATION_SURCHARGE = {
    "autonome":  21,
    "collectif": 90,
}

# Société is flat-rate: 1104 FCFA/m^3 of water + sanitation surcharge.
SOCIETE_WATER_BASE = 1104

# Reverse-solver bounds.
SOLVER_VOL_MIN = 0.0
SOLVER_VOL_MAX = 1000.0
SOLVER_ITERATIONS = 60
