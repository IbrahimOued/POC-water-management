"""Streamlit UI for the Water Billing Reverse Calculator (POC).

Run with:
    streamlit run app.py
"""

import streamlit as st

from calculator import compute_menage, compute_societe

st.set_page_config(page_title="Water Billing Reverse Calculator", page_icon="💧")

st.title("💧 Water Billing Reverse Calculator")
st.caption(
    "Estimer la consommation d'eau (m³) à partir d'un montant payé (FCFA). "
    "POC — tarifs ménage (tranches) + société (forfaitaire)."
)

with st.form("billing_form"):
    col1, col2 = st.columns(2)
    with col1:
        montant = st.number_input(
            "💰 Montant envoyé (FCFA)",
            min_value=0.0,
            value=10_000.0,
            step=500.0,
            format="%.2f",
        )
        type_client = st.selectbox(
            "👤 Type client",
            options=["menage", "societe"],
            format_func=lambda v: "Ménage" if v == "menage" else "Société",
        )
    with col2:
        type_assainissement = st.selectbox(
            "🚰 Type assainissement",
            options=["autonome", "collectif"],
            format_func=lambda v: v.capitalize(),
        )
    submitted = st.form_submit_button("Calculer", type="primary")

if submitted:
    if type_client == "menage":
        result = compute_menage(montant, type_assainissement)
    else:
        result = compute_societe(montant, type_assainissement)

    if "note" in result:
        st.warning(result["note"])

    st.subheader("Résultat")
    c1, c2 = st.columns(2)
    c1.metric("Volume estimé", f"{result['volume']:.3f} m³")
    c2.metric("Total calculé", f"{result['total']:,.0f} FCFA")

    st.markdown("### Détail")
    st.write(
        {
            "Eau (FCFA)":             round(result["eau"], 2),
            "Assainissement (FCFA)":  round(result["assainissement"], 2),
            "TVA (FCFA)":             round(result["tva"], 2),
            "Redevance (FCFA)":       round(result["redevance"], 2),
            "Total (FCFA)":           round(result["total"], 2),
        }
    )

    # Sanity check: did the solver recover the input?
    delta = result["total"] - montant
    if abs(delta) > 1.0 and "note" not in result:
        st.info(
            f"Écart solveur: {delta:+.2f} FCFA "
            f"(précision numérique du solveur de bisection)."
        )

    with st.expander("Paramètres utilisés"):
        st.json(
            {
                "montant_envoye": montant,
                "type_client": type_client,
                "type_assainissement": type_assainissement,
            }
        )
