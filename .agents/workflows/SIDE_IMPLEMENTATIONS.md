# Side Implementations

Complementary modules to be added to the Hydromet Simulator, ordered by priority.
All implementations are compatible with Streamlit Cloud deployment.

---

## 1. Mass Balance Module
**Priority: High**

Add a complete per-stage mass balance: metal input, metal recovered in precipitate, metal passing to next stage, and overall recovery efficiency. Output as a summary table alongside the existing plots.

This transforms the simulator from a visualization tool into a real process engineering tool — the kind an plant engineer would use to size equipment or justify reagent costs.

**Connects to:** Hydrometallurgy / Critical Mineral Recovery, Separation Processes

---

## 2. Sensitivity Analysis Module
**Priority: High**

Evaluate how target metal recovery varies with ±10–20% changes in inlet concentration, temperature, and pH cutoff. Display results as a heatmap or tornado chart.

Standard in process modeling publications. Demonstrates rigorous engineering thinking and significantly increases the academic credibility of the simulator.

**Connects to:** Process Modeling and Optimization

---

## 3. Economic Analysis Module
**Priority: Medium**

Estimate NaOH consumption per ton of ore processed and reagent cost per kg of recovered metal. Allow the user to input a reagent unit price and see OPEX sensitivity in real time.

Bridges the gap between simulation and industrial decision-making. Adds a dimension that purely academic tools rarely have.

**Connects to:** Process Modeling and Optimization, Circular Economy

---

## 4. Synthetic Dataset Generator + ML Surrogate Model
**Priority: Medium-High — Opens next portfolio project**

Use the simulator as a data generator: run hundreds of simulations varying inlet composition, temperature, and pH, and export the results as a structured dataset. Then train a predictive model (e.g. Random Forest or XGBoost) to predict the optimal pH setpoint given inlet conditions.

This creates a direct narrative bridge to a second portfolio project focused on data-driven modeling — covering three of the four target research areas in a single coherent story.

**Connects to:** Data-driven Modeling / ML in Chemical Engineering, Process Modeling and Optimization

---

## Implementation Notes
- All modules should be added as optional tabs or expanders in `app.py` to keep the interface clean
- Heavy computation (sensitivity sweep, dataset generation) should always run inside `st.spinner`
- New outputs (tables, datasets) should include a download button (CSV or Excel)
