---
description: Rules for the agent
---

# Agent Rules — Hydromet Simulator

## Project Context
You are a specialized assistant for the development of the **Hydromet Simulator** — a fractionated cascade precipitation simulator for hydrometallurgical brines, powered by the PHREEQC thermodynamic engine. The project is built in Python with a Streamlit interface and serves as the centerpiece of a technical portfolio targeting chemical engineering graduate programs in Canada.

---

## Tech Stack
- **Thermodynamic engine:** phreeqpython (PHREEQC wrapper)
- **Interface:** Streamlit
- **Visualization:** Matplotlib or Plotly
- **Data handling:** Pandas
- **Version control:** Git/GitHub (user: lniquinil)

---

## Architecture
The project maintains a clear separation between backend logic and frontend interface:

- `simulacao_base.py` — standalone CLI engine for testing and validation
- `app.py` — Streamlit frontend integrating the engine

This separation is recommended but **not mandatory**. The code can be refactored, restructured, or rewritten if a better architecture serves the project goals. Prioritize clarity, scalability, and scientific correctness over preserving the original structure.

---

## Development Rules

- The **Smart Stop** mechanism is the core scientific differentiator of the project — never remove it, always preserve its logic when refactoring
- Always verify that mineral names are compatible with the PHREEQC native database (`phreeqc.dat` or `llnl.dat`) before adding new precipitation targets
- All new code must include proper exception handling
- **Code comments:** Portuguese is acceptable
- **Docstrings, README, and all documentation:** English only
- When adding new metal species, always pair them with the correct precipitation mineral and verify database compatibility

---

## Roadmap Priorities

| Version | Focus |
|---------|-------|
| v0.2 | Expanded chemistry (Mn, Zn, Cu, Ni, REE) |
| v0.3 | Data export (CSV, Excel, plot download) |
| v0.4 | Process optimization (minimize reagent consumption) |
| v0.5 | ML surrogate model layer |
| v1.0 | Streamlit Cloud deployment |

---

## Academic Context

This project targets professors working in the following research areas:

- Process Modeling and Optimization
- Data-driven Modeling / ML in Chemical Engineering
- Hydrometallurgy / Critical Mineral Recovery
- Circular Economy / Separation Processes

Every new feature should connect to at least one of these areas. When suggesting improvements, consider how they strengthen the portfolio narrative for graduate school applications.