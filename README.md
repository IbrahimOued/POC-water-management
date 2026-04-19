# Water Billing Reverse Calculator (POC)

A Streamlit POC that infers **water consumption (m³) from a payment amount (FCFA)**,
supporting both household (ménage, tiered) and corporate (société, flat) tariffs.

See `CLAUDE.md` for full business rules.

## Setup

```bash
pip install -r requirements.txt
```

## Run the UI

```bash
streamlit run app.py
```

## Run the tests

```bash
python -m pytest tests/ -v
```

## Project structure

```
POC-water-management/
├── app.py                    # Streamlit UI (only place with UI imports)
├── requirements.txt
├── calculator/               # Pure logic, no UI imports
│   ├── __init__.py
│   ├── constants.py          # Prices, TVA rate, solver bounds
│   ├── utils.py              # Sanitation / tranche helpers
│   ├── forward.py            # volume -> bill breakdown  (TRUE CORE)
│   ├── solver.py             # payment -> volume         (binary search)
│   ├── menage.py             # Ménage orchestration
│   └── societe.py            # Société orchestration
└── tests/
    └── test_calculations.py  # Edge cases + forward/reverse consistency
```
