# Side Implementations

Status updated after the v0.5 refactor.
Priority order reflects dependencies: nothing downstream is trustworthy until the chemistry core is correct.

---

## 0. Fix the Chemistry Core (BLOCKER)
**Status: Done.** The conservation tests pass for every species with a mineral, in both databases.

Original findings:
- `PhreeqPython()` is called without a database, so the library default (`vitens.dat`) is used while README and UI say `phreeqc.dat`. Load the intended database explicitly.
- With `llnl.dat`, the minerals for Fe, Al, Zn and Y do not exist and the error is silently swallowed. Use the correct mineral names per database and warn the user when a phase is missing.
- `solution.total()` undercounts dissolved S and Fe (e.g. 50 mmol S reads as 37.7 at pH 2). Use `total_element()` and verify with a test that the input equals the reading before any reagent is added.
- The Smart Stop does not record the step that triggers it, and the 5000 mmol NaOH limit stops silently while the app reports success. Record the trigger step and show a warning when the limit is what stopped the run.

**Done when:** a mass-conservation test passes for every supported species in the chosen database.

---

## 1. Automated Tests
**Status: Done** (`tests/`).

Minimum set: mass conservation per stage, existence of each mineral in the selected database, Smart Stop stopping at the expected point on a known case, and the presets loading their full composition.

**Connects to:** Process Modeling and Optimization (credibility of the model)

---

## 2. Mass Balance Module
**Status: Done.**

After item 0, add global recovery and include the single-tank balance in the export. Define the terms once:
- Protected metal: recovery = fraction that remains dissolved.
- Impurities: removal = fraction that precipitated.

**Connects to:** Hydrometallurgy / Critical Mineral Recovery, Separation Processes

---

## 3. Validation Against the Literature
**Status: Comparison done for Fe, Al and Mg; Fe and Al disagree in the default database.** An AMD-calibrated option was added; it needs an independent study to test it. See `docs/VALIDATION.md`.

Compare simulated precipitation curves with published solubility data for a few well-documented cases (Fe(III), Al, Mg hydroxides). Verify every value in the original source before citing it. Report the discrepancies honestly, including where the model disagrees.

This matters more to a professor than additional modules.

**Connects to:** Process Modeling and Optimization

---

## 4. Rebuild the NaOH Optimizer and the Presets
**Status: Done.** Preset descriptions were corrected; Ni, Co and Li were not added.

- The optimizer requires removing at least 50% of the target (default 90%) while the Smart Stop halts at 1% loss, so the goals contradict each other. Reformulate as: maximize removal of impurities subject to a maximum loss of the protected metal.
- The optimizer raises the initial pH without counting the NaOH needed to get there.
- Presets only update pH, not species or concentrations. "Laterite" mentions Ni and Co and "Lithium" mentions Li, none of which exist in the simulator. Either load the full composition or fix the descriptions.

**Connects to:** Process Modeling and Optimization

---

## 5. Sensitivity Analysis
**Status: Done.**

The current analysis varies initial pH and the target metal's removal barely changes (up to 1 percentage point), so it is not informative. Vary the cutoff pH and report impurity removal and protected-metal loss. Fix the tornado legend, which says the color shows ±10/20% when it shows the sign of the result.

**Connects to:** Process Modeling and Optimization

---

## 6. Economic Analysis Module
**Status: Done.** Cost is allocated by the OH- each metal consumes.

Cost is computed per ton of solution, but the plan calls for per ton of ore. Add the metal grade as an explicit input with a visible default. The per-kg cost currently assigns the whole stage NaOH cost to each metal, so the values cannot be summed; allocate or state it clearly.

**Connects to:** Process Modeling and Optimization, Circular Economy

---

## 7. Offline Precomputation and Caching
**Status: Done.** The time limit is 60 s per titration.

- `otimizar_naoh` took 125–181 s when protecting Al; a single titration up to the limit took 8–26 s. Precompute results for the presets offline and save them (parquet or CSV), and let the app read them.
- Add a pH ceiling as a stop condition for titrations.
- Add `st.cache_data` so changing the NaOH price does not wipe the displayed result.
- Free-form user compositions still need live calculation; keep a spinner and a timeout.
- Check that solutions created in the shared engine are released and that matplotlib figures are closed.

---

## 8. Synthetic Dataset Generator + ML Surrogate Model
**Status: Not done. Waiting for an independent test of the AMD-calibrated option (item 3).**

Only after items 0 to 3. Generate the dataset offline (Parquet), never inside the app. A surrogate of a deterministic simulator is justified by speed for optimization, so the evaluation must be on inlet conditions never seen in training, and the comparison against running PHREEQC directly must be reported honestly.

**Connects to:** Data-driven Modeling / ML in Chemical Engineering

---

## Housekeeping
**Status: Done.**
- Version labels: README, ROADMAP and the app screen say v0.3 while the last commit is v0.4. Mark v0.4 as incomplete until items 0, 1 and 4 are done.
- Remove the ROADMAP claim that Ni is implemented, and align the v0.3.1 and v1.0 preset items.
- README says "counter-current" but the flow is one direction; says Python 3.8+ but `economics.py` needs 3.9+; omits numpy and the newer modules.
- Pin dependency versions in `requirements.txt` to the ones tested (phreeqpython 1.6.2, Streamlit 1.68.0).
- Numbers in the README (such as "14 species") are hand-written; derive them from the code or remove them.
