# Development Roadmap

## Current State (v0.5, validation and ML pending)
- [x] PHREEQC thermodynamic engine integrated
- [x] Single-tank titration with Smart Stop
- [x] Cascade circuit (multi-tank in series)
- [x] Press-filter simulation between stages
- [x] Streamlit web interface with sidebar inputs
- [x] Dissolved concentration plots

---

## v0.2 — Expanded Chemistry ✅
- [x] Add configurable metal species: Mn²⁺, Zn²⁺, Cu²⁺
- [x] Add Mg²⁺ to web interface (was CLI-only)
- [x] Allow user to define custom cascade stage order
- [x] Add rare earth elements (REE): La, Ce, Pr, Nd, Sm, Y
- [x] Toggle between phreeqc.dat (USGS) and llnl.dat (LLNL) thermodynamic databases
- [ ] Add Ni²⁺ (not in phreeqc.dat)
- [ ] (Fe, Al, Mg compared; Fe and Al disagree, see docs/VALIDATION.md) Validate against published experimental data (literature benchmarking)

## v0.3 — Data & Export ✅
- [x] Export simulation results to CSV
- [x] Export results to formatted Excel report
- [x] Add mass balance summary table (input vs. output per stage)
- [x] Download button for plots (PNG)

## v0.3.1 — Quick Wins ✅
- [x] Mass balance table added to single-stage mode (was cascade-only)
- [x] Composition presets: acid mine drainage, laterite leach, Mg/Ca brine

## v0.4 — Process Optimization
- [x] Maximize impurity removal with minimum NaOH, for a maximum loss of the protected metal
- [x] Sensitivity analysis: cutoff pH, temperature and concentrations
- [x] NaOH vs. impurity removal curve (non-dominated points flagged in the CSV)

## v0.5 — Reliable core
- [x] Correct database, minerals and dissolved totals
- [x] Automated tests
- [x] Precomputed presets and caching

## v0.6 — ML / Data-Driven Layer (after validation)
- [ ] Train surrogate model on simulation outputs
- [ ] Predict optimal pH setpoint given inlet composition
- [ ] Compare thermodynamic model vs. ML predictions
- [ ] Connect to real process data (if available)

## v1.0 — Deployment
- [ ] Deploy to Streamlit Cloud (public URL)
- [x] Add example presets (done in v0.3.1, fixed in v0.5)
- [ ] Write scientific documentation / methodology section
- [ ] Publish as portfolio centerpiece

---

## Research Connections

| Feature | Research Area |
|---------|--------------|
| PHREEQC engine | Process Modeling and Optimization |
| Cascade circuit | Separation Processes / Hydrometallurgy |
| Smart Stop logic | Critical Mineral Recovery |
| ML surrogate model | Data-driven Modeling in Chemical Engineering |
| Circular Economy framing | Circular Economy / Waste Valorization |
