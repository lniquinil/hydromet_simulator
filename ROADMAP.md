# Development Roadmap

## Current State (v0.3)
- [x] PHREEQC thermodynamic engine integrated
- [x] Single-tank titration with Smart Stop
- [x] Cascade circuit (multi-tank in series)
- [x] Press-filter simulation between stages
- [x] Streamlit web interface with sidebar inputs
- [x] Real-time dissolved concentration plots

---

## v0.2 — Expanded Chemistry ✅
- [x] Add configurable metal species: Mn²⁺, Zn²⁺, Cu²⁺, Ni²⁺
- [x] Add Mg²⁺ to web interface (was CLI-only)
- [x] Allow user to define custom cascade stage order
- [x] Add rare earth elements (REE): La, Ce, Pr, Nd, Sm, Y
- [x] Toggle between phreeqc.dat (USGS) and llnl.dat (LLNL) thermodynamic databases
- [ ] Validate against published experimental data (literature benchmarking)

## v0.3 — Data & Export ✅
- [x] Export simulation results to CSV
- [x] Export results to formatted Excel report
- [x] Add mass balance summary table (input vs. output per stage)
- [x] Download button for plots (PNG)

## v0.3.1 — Quick Wins ✅
- [x] Mass balance table added to single-stage mode (was cascade-only)
- [x] Composition presets: AMD Brine, Laterite Leach, Lithium Brine

## v0.4 — Process Optimization
- [ ] Minimize NaOH consumption given purity constraint
- [ ] Sensitivity analysis: pH tolerance vs. product recovery
- [ ] Pareto front: reagent cost vs. metal recovery efficiency

## v0.5 — ML / Data-Driven Layer
- [ ] Train surrogate model on simulation outputs
- [ ] Predict optimal pH setpoint given inlet composition
- [ ] Compare thermodynamic model vs. ML predictions
- [ ] Connect to real process data (if available)

## v1.0 — Deployment
- [ ] Deploy to Streamlit Cloud (public URL)
- [ ] Add example presets (AMD brine, lithium brine, laterite leach)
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
