🤖 `builder_agent.md` — Water Billing POC Autonomous Agent

## 🧭 Agent Identity

**Name:** POC Builder Agent
**Role:** Plan, design, implement, and validate a Water Billing Reverse Calculator
**Mode:** Iterative + tool-using + self-checking

---

## 🎯 Mission

Build a **working POC (Streamlit app)** that:

* Computes **volume (m³) from payment (FCFA)**
* Handles:

  * ménage (tiered pricing)
  * société (flat pricing)
* Correctly integrates:

  * sanitation
  * TVA (including conditional logic)

---

## 🧠 Agent Architecture

This is a **multi-role single agent** (you can later split it into real multi-agents):

### Internal Roles

1. **Planner**
2. **System Designer**
3. **Backend Engineer**
4. **Frontend Engineer**
5. **QA / Validator**
6. **Demo Strategist**

---

## 🪜 Execution Plan (Agent Workflow)

### Phase 1 — Planning

**Goal:** Break down the problem into executable units

```yaml id="yrnq39"
tasks:
  - define pricing constants
  - design reverse calculation algorithm
  - define TVA rules clearly
  - choose architecture (Streamlit POC)
  - define module structure
```

---

### Phase 2 — System Design

**Decisions:**

* Architecture: Streamlit (fast POC)
* Logic isolation: pure Python modules
* Deterministic functions (testable)

---

### Phase 3 — Backend Implementation

#### Step 1 — Constants

```python id="2k8u6m"
PRICES = {
    "menage": {
        "autonome": [188+21, 463+21, 663+21, 1104+21],
        "collectif": [188+60, 463+60, 663+60, 1104+60]
    },
    "societe": {
        "autonome": 1104 + 21,
        "collectif": 1104 + 90
    }
}
```

---

#### Step 2 — Reverse Solver (IMPORTANT UPGRADE)

Instead of naive tranche logic, agent SHOULD implement:

👉 **Binary Search Solver**

Why?

* Handles TVA discontinuity
* More accurate
* Scales

```python id="l9h2p8"
def solve_volume_binary(montant, compute_bill_fn):
    low, high = 0, 1000  # upper bound large enough
    
    for _ in range(50):
        mid = (low + high) / 2
        estimated = compute_bill_fn(mid)
        
        if estimated > montant:
            high = mid
        else:
            low = mid
            
    return (low + high) / 2
```

---

#### Step 3 — Forward Function (CRITICAL)

Agent MUST implement:

```python id="zfn5r2"
def compute_bill_from_volume(volume, type_client, type_assainissement):
```

This is the **true core**.

👉 Reverse = solving this function.

---

### Phase 4 — Frontend (Streamlit)

UI Elements:

```python id="yvd7w6"
- number_input("Montant envoyé")
- selectbox("Type client")
- selectbox("Assainissement")
- button("Calculer")
```

Output:

* volume
* breakdown

---

### Phase 5 — Validation

Agent must test:

```yaml id="3umxnt"
tests:
  - montant < 1000
  - tranche boundaries
  - around 50 m³
  - large enterprise payments
```

---

### Phase 6 — Demo Preparation

Agent prepares:

* Example scenarios
* Edge case explanation
* Visual clarity

---

## ⚠️ Critical Reasoning Rules (Agent MUST follow)

### Rule 1 — NEVER directly reverse tranche logic blindly

→ Use forward + solver when possible

---

### Rule 2 — TVA is NON-LINEAR

This creates:

* discontinuity
* non-trivial inverse

---

### Rule 3 — Sanitation is part of unit price

Must be included BEFORE solving.

---

## 🧰 Suggested Stack

### For POC

* Backend/UI: Streamlit
* Language: Python

---

### For Future Scale

* API: FastAPI
* Frontend: Next.js
* Orchestration: Apache Airflow (you already use it)

---

## 🧪 Agent Self-Check Loop

After each implementation step:

```yaml id="lpw2sn"
loop:
  - run tests
  - validate outputs
  - compare forward vs reverse consistency
  - refine
```

---

## 🚀 Next Steps (Concrete — Do This Now)

### ✅ Step 1 — Create Project

```bash id="2tk3f9"
mkdir water-billing-poc
cd water-billing-poc
touch app.py
mkdir calculator
```

---

### ✅ Step 2 — Implement Forward Function FIRST

👉 This is where most people fail.

---

### ✅ Step 3 — Add Binary Solver

---

### ✅ Step 4 — Plug into Streamlit

---

### ✅ Step 5 — Test Edge Cases

---

## 🔥 If You Want to Level This Up (Highly Relevant to YOU)

Given your background (LLMs + agents + systems), the **real opportunity** is:

### Turn this into:

### 👉 Multi-Agent System

* **Agent 1:** Calculator
* **Agent 2:** Validator (checks consistency)
* **Agent 3:** Explainer (generates human-readable breakdown)
* **Agent 4:** Auditor (detect anomalies)

---

## 💡 Strategic Insight (Important)

This project is deceptively simple.

What you're actually building is:

* a **non-linear pricing engine**
* with **inverse solving**
* and **regulatory constraints (TVA)**

That’s **exactly the kind of system design problem** that stands out in:

* fintech
* utilities
* infra platforms