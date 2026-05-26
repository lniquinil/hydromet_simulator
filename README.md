# Hydromet Simulator
### Fractionated Precipitation Simulator for Hydrometallurgical Brines

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red.svg)](https://streamlit.io/)
[![PHREEQC](https://img.shields.io/badge/Engine-PHREEQC-green.svg)](https://www.usgs.gov/software/phreeqc)
[![Status](https://img.shields.io/badge/Status-v0.3-brightgreen.svg)]()
[![REE](https://img.shields.io/badge/REE-6_Elements-purple.svg)]()

---

## Scientific Motivation

Hydrometallurgical operations in regions like Minas Gerais, Brazil, generate complex polymetallic brines containing dissolved Fe, Al, Ca, Mg, and sulfate. Recovering valuable metals from these streams — while minimizing reagent consumption and avoiding co-precipitation losses — is a central challenge in sustainable mineral processing.

This simulator models **fractionated cascade precipitation**: a sequential tank-by-tank process where pH is raised incrementally, precipitating metals in order of their solubility products. A **Smart Stop** mechanism monitors ion concentrations in real time and halts base injection exactly before a target metal begins to co-precipitate — maximizing product purity and minimizing OPEX.

The thermodynamic engine is powered by **PHREEQC** (USGS), a geochemical speciation model widely used in academic and industrial contexts.

---

## Features

- **14 configurable species** — Fe³⁺, Al³⁺, Ca²⁺, Mg²⁺, Mn²⁺, Zn²⁺, Cu²⁺, SO₄²⁻ + REE: La³⁺, Ce³⁺, Pr³⁺, Nd³⁺, Sm³⁺, Y³⁺
- **Dual thermodynamic database** — toggle between phreeqc.dat (USGS) and llnl.dat (LLNL) for cross-validation
- **Single-tank mode** — titrate a brine to a target pH and monitor dissolved ion evolution
- **Cascade mode** — simulate multiple tanks in series, with configurable stage order
- **Smart Stop** — automatic halt when target metal solubility threshold is reached
- **Mass balance** — input vs. output summary for each stage
- **Data export** — download results as CSV, Excel (formatted), or PNG plots
- **Interactive web interface** — built with Streamlit, configurable via sidebar
- **Real-time thermodynamic plots** — dissolved concentration vs. pH for all species

---

## Project Structure

```
hydromet_simulator/
│
├── app.py                  # Streamlit frontend (UI only)
├── engine.py               # Backend: PHREEQC motor + cascade + mass balance
├── export.py               # Export module: CSV, Excel, PNG
├── locales.py              # Internationalization (PT-BR / EN)
├── simulacao_base.py       # CLI wrapper (imports from engine.py)
├── requirements.txt        # Python dependencies
├── packages.txt            # System dependencies (Streamlit Cloud)
├── database/
│   └── llnl.dat             # LLNL thermodynamic database (USGS)
├── .streamlit/
│   └── config.toml          # Theme and server settings
├── ROADMAP.md
└── README.md
```

---

## Installation

```bash
# Clone the repository
git clone https://github.com/lniquinil/hydromet_simulator.git
cd hydromet_simulator

# Install dependencies
pip install -r requirements.txt

# Run the web app
streamlit run app.py

# Or run the CLI version
python simulacao_base.py
```

---

## Dependencies

```
streamlit>=1.28.0
pandas>=1.5.0
matplotlib>=3.6.0
phreeqpython>=1.5.0
xlsxwriter>=3.1.0
```

---

## How It Works

### The Thermodynamic Engine (`engine.py`)
Each simulation step:
1. Adds an increment of base (NaOH) to the solution
2. Queries PHREEQC for the new equilibrium speciation
3. Forces precipitation of supersaturated minerals (press-filter simulation)
4. Checks the Smart Stop condition for the target ion

### The Cascade Circuit
Each tank receives the overflow from the previous one — the dissolved fraction that passed through the press filter. pH and chemistry are carried forward, simulating a real counter-current circuit.

### Metal Registry
All metal species are defined in a central `METAL_REGISTRY` dictionary with:
- PHREEQC key, display label, associated mineral phase, plot color, and default concentration
- New metals can be added by extending the registry in `engine.py`

### Mass Balance
After each cascade simulation, a mass balance table shows:
- Input and output concentrations for each ion at each stage
- Amount precipitated and removal percentage

---

## Example: 3-Metal Brine

| Stage | Target (saved) | Precipitate (removed) |
|-------|---------------|-----------------------|
| Tank 1 | Al³⁺ | Fe(OH)₃ |
| Tank 2 | Mg²⁺ | Al(OH)₃ |

---

## Roadmap

See [ROADMAP.md](ROADMAP.md) for the full development plan.

- [x] v0.1 — Core engine + Streamlit interface
- [x] v0.2 — Expanded chemistry (14 species, REE, dual database toggle)
- [x] v0.3 — Data export (CSV, Excel, PNG) + mass balance
- [ ] v0.4 — Process optimization (minimize NaOH, sensitivity analysis)
- [ ] v0.5 — ML surrogate model
- [ ] v1.0 — Deployment + presets + documentation

---

## Context

Developed as part of a technical portfolio focused on computational hydrometallurgy and digital process modeling — bridging chemical engineering domain knowledge with modern software tools.

**Keywords:** hydrometallurgy, fractionated precipitation, PHREEQC, critical mineral recovery, process simulation, digital twin, Minas Gerais

---

## Author

**lniquinil** — Chemical Engineer, Minas Gerais, Brazil  
[GitHub](https://github.com/lniquinil)
