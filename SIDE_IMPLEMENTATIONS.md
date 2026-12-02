# Side Implementations

Status after v0.5.2 (reported by the Claude Code session, 02/12/2026).
Updated after checking the code.

---

## Done in v0.5.x

### Chemistry core (was the blocker)
- Database loaded explicitly (the app used to say `phreeqc.dat` but ran `vitens.dat`). Four chemistry options now exist, including a calibrated one and one with sulfate solids (v0.5.2).
- LLNL: Fe, Al, Zn and Y minerals now precipitate. The app stops with an error when a mineral is missing.
- Dissolved totals fixed (50 mmol S used to read as 37.7).
- Mn now uses Mn(OH)2 instead of an oxygen-dependent mineral. Limitation to document: in practice Mn is often removed by oxidation.
- Cascade passes the whole solution between tanks, with no mass loss.

### Smart Stop
- Still stops at 99% of the initial value, now adjustable; the triggering step is recorded and the previous step is the result.
- Smaller doses near the stop. Also stops by pH, NaOH or time, and the app states the reason.

### Analyses
- Mass balance with global recovery, included in every Excel export.
- NaOH optimizer reformulated: maximize impurity removal subject to a limit on loss of the protected metal; counts all NaOH.
- Sensitivity now varies the cutoff pH and reports impurity removal and protected-metal loss.
- Economics: cost per ton of ore added; metal costs add up to the total.

### App and project
- Presets load the full composition; results in tabs; changing the NaOH price keeps the result; presets have precomputed results.
- 297 automated tests, pinned dependencies, updated README and ROADMAP.

---

## Open Items, in Priority Order

### 1. Independent Validation Check
**Status: Partial.**

- Fe, Al and Mg were compared with published data. Mg: 16.84 vs 17.1 ± 0.2 (an equilibrium constant, not a process measurement).
- The calibrated option brought Fe at pH 3.0 to 1.4–26 mg/L vs 1.3–4.2 measured; the top of the range is still about 6 times high.
- **The calibration data and the comparison data are the same study (Mitchell & Wildeman, 1996). This is a fit, not a validation.**
- Independent field test done (Nordstrom, 2020): mixed. Al is 4% low, pH is 0.75 low, Fe could not be judged. Details in `docs/VALIDATION.md`.
- Sulfate solids added (v0.5.2) and tested. Best pH in the field case (0.36 to 0.41 low), Al 13% low to 12% high. In the laboratory data better than the default, still too soluble. Constants and field case are from the same paper.
- Next: more field cases.
- Rare earths (La, Ce, Pr, Nd, Sm, Y) have not been compared with any measurements.

**Connects to:** Process Modeling and Optimization

### 2. Review the Tests Yourself
**Status: Not done.**

The tests were written by the same agent that fixed the code and may repeat its assumptions. Verify by hand at least one mass-conservation case (input = solution + sludge) and read the tests for Smart Stop and the mineral checks.

### 3. Optimizer vs Brute Force
**Status: Done.** All 40 cases agreed. Recorded in `docs/VALIDATION.md`. This checks the search, not the chemistry.

The optimizer went from 125–181 s to about 0.1–0.2 s because the method changed (one simulation instead of 25). Compare its result with a brute-force sweep on 2 or 3 cases and record the agreement in the validation report.

### 4. Scope Decision: Ni, Co, Li
**Status: Decided. Not added.** Preset descriptions only say that they are not modeled.

Kept out until Fe and Al are reliable.

### 5. Remaining Cleanups
**Status: Done (checked in the code).** The tornado color shows the input change, solutions and figures are released, the README no longer says "counter-current", and the metal grade is a visible input (default 1%). Open: the minimum Python version was not tested (3.12 was).

### 6. Synthetic Dataset + ML Surrogate
**Status: Not done. Do last. Blocked by item 1.**

Generate the dataset offline (Parquet), never inside the app. Evaluate on inlet conditions never seen in training, and report honestly how it compares with running PHREEQC directly. A surrogate is justified by speed for optimization, not as a feature in itself.

**Connects to:** Data-driven Modeling / ML in Chemical Engineering

---

## Before Publishing
- Confirm v0.5.2 is shown at the top of the live app.
- Open the app after it has gone to sleep and check how long it takes to wake up; mention it on the portfolio site.

## Wording Guardrails

| Do not say | Say |
|---|---|
| "Validated model" | "Compared with published data" (state what the calibration used) |
| "Uses machine learning" | Nothing yet |
| "Validated for rare earths" | "Rare earths are modeled but not yet compared with measurements" |
| "Models nickel, cobalt or lithium" | Do not mention |
| "v0.5.2 is live" | Only after seeing the version in the app |

Suggested lead for the portfolio: start from the question (how to stop NaOH dosing before the metal of interest precipitates), then show the documented errors and corrections as evidence of rigor.
