# 📄 claude.md — Water Billing Reverse Calculator (POC)

## 🧭 Project Overview

Build a **Water Billing Reverse Calculation App** that determines **water consumption (m³)** from a **payment amount (FCFA)**.

The system supports:

* Household customers (tarif ménage, tiered pricing)
* Corporate customers (tarif société, flat pricing)

⚠️ Core complexity:
This is a **reverse pricing engine** (montant → volume), not a standard billing system.

---

## 🎯 POC Goal

Deliver a **simple, interactive web app** where a user can:

* Input:

  * amount paid
  * customer type
  * sanitation type
* Instantly get:

  * estimated water consumption (m³)
  * cost breakdown (water, sanitation, TVA, fees)

---

## ⚙️ Functional Scope

### Inputs

```json
{
  "montant_envoye": number,
  "type_client": "menage" | "societe",
  "type_assainissement": "autonome" | "collectif"
}
```

---

## 🧠 Core Business Logic

### 1. Fixed Fee Deduction

```python
montant_net = montant_envoye - 1000
```

---

## 🏠 Household Pricing (Menage)

### Real price per m³ (IMPORTANT)

| Tranche | Base | Autonome | Collectif |
| ------- | ---- | -------- | --------- |
| T1      | 188  | 209      | 248       |
| T2      | 463  | 484      | 523       |
| T3      | 663  | 684      | 723       |
| T4      | 1104 | 1125     | 1164      |

👉 You MUST use these “effective prices” in reverse calculation.

---

### Reverse Algorithm (Core Engine)

```python
def compute_volume_menage(montant_net, prices):
    reste = montant_net
    volume = 0

    tranches = [
        (8, prices["T1"]),
        (7, prices["T2"]),
        (10, prices["T3"]),
        (float("inf"), prices["T4"])
    ]

    for max_vol, price in tranches:
        max_cost = max_vol * price
        
        if reste <= max_cost:
            volume += reste / price
            return volume
        else:
            volume += max_vol
            reste -= max_cost

    return volume
```

---

### TVA Logic (CRITICAL)

```python
if volume > 50:
    tva = 0.18 * (eau + assainissement + 1000)
else:
    tva = 0.18 * (assainissement + 1000)
```

---

## 🏢 Corporate Pricing (Societe)

### Formula

```python
price_m3 = 1104 + assainissement
volume = (montant_envoye - 1000) / price_m3
tva = 0.18 * montant_envoye
```

---

## 🧱 Architecture (POC)

### Option 1 (Recommended — Fastest Demo)

* Frontend: Streamlit
* Backend: Python (embedded logic)
* Deployment: local / Streamlit Cloud

👉 Why:

* 1 file
* instant UI
* perfect for demos
* zero frontend overhead

---

### Option 2 (More “product-like”)

* Frontend: Next.js
* Backend: FastAPI
* API-first design

👉 Use this only if client expects scalability discussion.

---

## 🧩 Suggested Project Structure

### Streamlit POC

```
water-billing-poc/
│
├── app.py
├── calculator/
│   ├── __init__.py
│   ├── menage.py
│   ├── societe.py
│   └── utils.py
│
├── tests/
│   └── test_calculations.py
│
└── README.md
```

---

## 🧮 Core Modules

### `menage.py`

* tranche-based reverse calculation
* TVA condition handling

### `societe.py`

* simple division logic

### `utils.py`

* sanitation pricing
* shared constants

---

## 🖥️ UI (POC)

### Minimal Interface

* Input:

  * 💰 Montant envoyé
  * 👤 Type client (dropdown)
  * 🚰 Type assainissement (dropdown)

* Output:

  * Volume estimé (m³)
  * Détail:

    * Eau
    * Assainissement
    * TVA
    * Redevance

---

## 🧪 Test Cases (MANDATORY)

### Edge Cases

1. Small amount (< 1000)
2. Exactly at tranche limits
3. Volume near 50 m³ (TVA switch)
4. Large enterprise payments

---

## ⚠️ Critical Pitfalls

### 1. TVA threshold (VERY IMPORTANT)

* Discontinuous behavior at 50 m³
* Reverse logic may require:

  * iterative refinement OR
  * post-adjustment

👉 For POC:
Compute volume first → adjust TVA → recompute total (acceptable approximation)

---

### 2. Reverse Calculation Accuracy

Strict solution = solving:

```
f(volume) = montant_envoye
```

👉 Future improvement:

* numerical solver (binary search)

---

## 🚀 Future Enhancements

* Add **binary search solver** for exact inverse pricing
* Multi-bill simulation
* Customer history
* Export PDF invoice
* Mobile app

---

## 💡 Demo Script (for client)

1. Enter 10,000 FCFA (ménage collectif)
2. Show volume calculation
3. Switch to société → compare
4. Increase amount → cross 50 m³ threshold
5. Highlight TVA impact

---

## 🧠 Strategic Note (Important for you)

This project is actually a **pricing engine problem**, not just CRUD.

If you position it well, you can evolve this into:

* a **utility billing SaaS**
* or a **general tariff simulation engine**

---

## ⚡ My Recommendation (based on your profile)

Go with:

👉 Streamlit POC + clean modular backend
👉 Then explain how you'd scale with FastAPI + React + Airflow for billing pipelines

---

If you want next step, I can:

* generate the full `app.py`
* implement the exact solver (binary search)
* or turn this into a **multi-agent system (calculator + validator + auditor)**
