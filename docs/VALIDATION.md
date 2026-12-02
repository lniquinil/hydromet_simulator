# Validation

**Status: Fe, Al and Mg were compared with published data. The agreement is poor for Fe, mixed for Al and fair for Mg.** Mn, Zn, Cu and the REE were not compared.

| Metal | Default database (phreeqc.dat) against measurements |
|---|---|
| Fe, pH 3.0 to 3.5 | 19 to 800 times too soluble |
| Al, pH 4.7, Al(OH)3(a) used by the app | 200 to 5,900 times too soluble |
| Al, pH 4.0 and 4.7, gibbsite | the measurement falls inside the model range |
| Al, pH 7.5 to 9.3, Al(OH)3(a) | about 7 times too soluble |
| Mg | about 1.8 times too insoluble |

## Iron and aluminum in acid: measured, source read

Source: Mitchell, K.G. and Wildeman, T.R., 1996, *Solubility of Fe(III) and Al in AMD by modelling and experiment*, [doi:10.21000/JASMR96010681](https://www.asrs.us/wp-content/uploads/2021/09/0681-Mitchell.pdf). Sulfate solutions, samples followed up to 96 h. Values are from the text, p. 683 to 685.

The paper does not state the sulfate of each sample, and sulfate raises solubility. The model was run with 1, 10 and 50 mmol, so each result is a range.

| Metal | pH | Measured (mg/L) | Model, phreeqc.dat | Model, llnl.dat |
|---|---|---|---|---|
| Fe | 3.0 | 1.3 to 4.2 | 79 to 1,039 | no result |
| Fe | 3.5 | 0.10 (average) | 8 to 61 | 40 to 89 |
| Al | 4.0 | 19 to 46 | Al(OH)3(a): no result; gibbsite: 13 to 308 | gibbsite: 4 to 81 |
| Al | 4.7 | 0.12 to 0.27 | Al(OH)3(a): 54 to 709; gibbsite: 0.14 to 3.5 | gibbsite: 0.04 to 0.73 |

"No result" means the solver failed or the answer passed 1,000 mmol/kg.

What it means:
- The model keeps Fe dissolved up to a higher pH than measured.
- In acid, gibbsite fits Al far better than the Al(OH)3(a) the app uses in phreeqc.dat. For fresh solid in alkaline water (section below), Al(OH)3(a) is closer.
- The authors measured log Ksp = -38.9 ± 0.3 for Fe and -34.1 ± 0.5 for Al. In the app's form (add 42) that is 3.1 and 7.9, against 4.891 for Fe(OH)3(a), 10.8 for Al(OH)3(a) and 8.11 for gibbsite.
- A compilation ([equilibriumdata](https://equilibriumdata.github.io/docs/COST/Fe.pdf)) lists 3.50 ± 0.20 for 2-line ferrihydrite; its columns are hard to read in the extracted text.
- Temperature was not stated in the parts read; 25 °C was assumed.
- One study is not enough to change the default constants. They were left as they were.

### AMD-calibrated option

The app offers a third choice: phreeqc.dat with the Fe and Al constants measured in this study (3.1 and 7.9). The two original databases are not changed.

| Metal | pH | Measured (mg/L) | AMD-calibrated model, 1 to 50 mmol sulfate |
|---|---|---|---|
| Fe | 3.0 | 1.3 to 4.2 | 1.4 to 26 |
| Fe | 3.5 | 0.10 | 0.13 to 1.0 |
| Al | 4.0 | 19 to 46 | 8 to 213 |
| Al | 4.7 | 0.12 to 0.27 | 0.09 to 2.2 |

This is **a fit, not a validation**: the same data set the constants. The independent tests are in the next section. The constants were derived with MINTEQA2, whose other constants differ from phreeqc.dat, and no temperature dependence is known. Outside pH 3 to 4.7 the option is untested or worse: in alkaline water (section below) it makes Al about 115 times too insoluble.

## Independent tests of the AMD-calibrated and sulfate options

**Result: no option is right everywhere. None is validated.**

The sulfate option is phreeqc.dat plus schwertmannite (Fe) and basaluminite (Al). Reactions and log K (18.5 and 24.0) are copied from the supplement of [Nordstrom (2020)](https://doi.org/10.3390/min10060547).

Check of the copy: running the author's own input file with our phases gives the paper's results (pH 4.58, Al 3.68 mg/L; paper 4.57 and 3.67). With Fe(OH)3 (log K 3.0) and basaluminite it gives pH 4.55 and Al 4.16, as in the paper.

### Field mixing test

Source: the same paper, tables 1 and 2. Acid mine water (pH 3.25) meets a clean creek, and the mixed water was measured. CO2 is open to the air, as in the paper. Our unreacted mix gives 8.74 mg/L Al against 8.75 in the paper.

Two runs: without O2 (Fe(II) stays as it is) and with O2 from air (all Fe(II) turns into Fe(III), as in the paper).

| Option | pH, no O2 | Al, no O2 (mg/L) | pH, with O2 | Al, with O2 (mg/L) |
|---|---|---|---|---|
| **Measured** | **4.90** | **5.06** | **4.90** | **5.06** |
| Default, Al(OH)3(a) | 5.34 | 6.35 | 5.31 | 7.73 |
| Default constants with gibbsite | 4.40 | 5.17 | 4.37 | 6.42 |
| llnl.dat | 4.27 | 3.83 | 4.25 | 4.33 |
| AMD-calibrated | 4.16 | 4.86 | 4.12 | 6.08 |
| Sulfate solids | 4.54 | 4.41 | 4.49 | 5.67 |

- pH: the sulfate option is the closest (0.36 to 0.41 too low).
- Al: without O2, gibbsite (2% high) and AMD-calibrated (4% low) are closer than sulfate (13% low). With O2, sulfate is the closest (12% high).
- Not fully independent for the sulfate option: the constants and this test come from the same paper. It was not established how much field data of this kind set them. The AMD constants do not come from this paper.
- Fe cannot be judged here. Most of the dissolved Fe was Fe(II), and the paper says fine iron particles passed the filter.
- Unit issue in the source: table 1 gives the creek alkalinity as HCO3, which we use. The author's input file omits "as HCO3", so PHREEQC reads it as CaCO3. That is why our sulfate result differs from the paper's.
- AMD and sulfate constants have no temperature correction; the mixed water was near 16 °C.

### Laboratory test of the sulfate option

Data: Mitchell & Wildeman (1996), above. They did not set the sulfate constants, but they did set the AMD ones. Each solid alone, 1 to 50 mmol sulfate.

| Metal | pH | Measured (mg/L) | Default | Sulfate solid | AMD-calibrated (fit to these data) |
|---|---|---|---|---|---|
| Fe | 3.0 | 1.3 to 4.2 | 79 to 1,039 | 6 to 70 | 1.4 to 26 |
| Fe | 3.5 | 0.10 | 8 to 61 | 0.8 to 3.9 | 0.13 to 1.0 |
| Al | 4.0 | 19 to 46 | no result | 70 to 538 | 8 to 213 |
| Al | 4.7 | 0.12 to 0.27 | 54 to 709 | 1.4 to 16 | 0.09 to 2.2 |

The sulfate solids are much closer than the default, but still too soluble.

Limits of the sulfate option:
- The app does not let a solid dissolve again, so a sulfate solid formed in acid stays even at high pH.
- The NaOH cost split uses 3 OH per Fe or Al. These solids need about 2.7 (Fe) and 2.5 (Al), so the split between metals is approximate. The total cost is not affected.

### Iron constants from other sources

Form: Fe(OH)3 + 3H+ = Fe3+ + 3H2O.

| Source | log K |
|---|---|
| AMD-calibrated option | 3.1 |
| Nordstrom (2020), used for acid mine water, citing earlier field data | 3.0 |
| [Yu et al. (2002)](https://www.jstage.jst.go.jp/article/geochemj1966/36/2/36_2_119/_pdf), 2-line ferrihydrite, nitrate solutions, 25 °C | 4.23 ± 0.70 (their 8.46 ± 1.40, for two Fe) |
| Range cited by Yu et al. | 3 to 5 |
| Default database | 4.891 |

Fe in acid mine water supports the AMD value. Clean lab ferrihydrite supports the default value. Yu et al. call theirs an apparent, not an equilibrium, constant. Schwertmannite, an iron sulfate, is only in the sulfate option.

### What we can say

In acid sulfate water both alternative options beat the default on the laboratory data. The sulfate option gave the closest pH in the one field case. Neither is proven. More field cases are needed.

## Optimizer against brute force

The optimizer uses one simulation. We compared it with separate runs at each dose (0, 1, 2 mmol...) in 40 cases (every preset, protected metal and chemistry option), 2861 runs in all. **All 40 agreed**: the optimizer never removed less than the brute force by more than 0.08 percentage points, and never used more than 0.8 mmol extra NaOH.

Both use the same PHREEQC engine, so this checks the search, not the chemistry. Reproduce: `python scripts/check_optimizer.py`.

## Aluminum in alkaline water: measured, primary source read

Source: Hem, J.D. and Roberson, C.E., 1967, *Form and Stability of Aluminum Hydroxide Complexes in Dilute Solution*, [USGS WSP 1827-A](https://pubs.usgs.gov/wsp/1827a/report.pdf), table 2, solutions 1 to 5. Fresh solid, aged 16 to 24 h, pH 7.50 to 9.26.

How the numbers were read: the scan lost the exponent of the concentration column. We recovered 1e-4 from the activities and constants printed in the same table.

Model setup: pure Al hydroxide in 0.01 mol/kg NaCl at 25 °C. The 0.01 is our approximation of the paper's dilute medium.

| Database | Solid | Model / measured (mean, log10) | In plain words |
|---|---|---|---|
| phreeqc.dat | Al(OH)3(a), used by the app | +0.84 | about 7 times too soluble |
| phreeqc.dat | Gibbsite | -1.85 | about 70 times too insoluble |
| llnl.dat | Gibbsite, used by the app | -2.44 | about 270 times too insoluble |

What it means:
- The real fresh solid lies between the model's amorphous and crystalline solids.
- In this pH range phreeqc.dat is closer.
- llnl.dat starts Al precipitation too early for a freshly formed solid.
- This test covers pH 7.5 to 9.3 only. For acid water, see the section above.

In the acid range the paper gives Ks0 = 10^-32.65 (± 0.3) for microcrystalline gibbsite. In the Al(OH)3 + 3H+ form that is 9.35 (42 - 32.65), against 10.8 for Al(OH)3(a) and 8.11 for gibbsite in phreeqc.dat. The same picture: the model brackets the measurement.

Reproduce: `python scripts/validate_literature.py`.

## Magnesium: measured constant, source read

Source: [Pannach et al. (2023)](https://www.frontiersin.org/articles/10.3389/fnuen.2023.1188789), table 2 and equation 2. For Mg(OH)2 + 2H+ = Mg2+ + 2H2O at 25 °C their own measurements give 17.16 ± 0.08 and 17.17 ± 0.03, and their overall mean is 17.1 ± 0.2. (Table 2 prints a minus sign because it writes the reaction backwards, equation 11.)

| Database | Constant | Against 17.1 |
|---|---|---|
| phreeqc.dat (added by this project) | 16.84 | about 1.8 times too insoluble |
| llnl.dat | 16.30 | about 6 times too insoluble |

Only the constants were compared, not solubility curves.

## Constants that nobody has checked yet

All come from the original project and were kept unchanged:
- phreeqc.dat: Cu(OH)2 and every REE constant (hydroxides and hydrolysis). The code attributed them to Wood (1990), Sholkovitz (1992) and NIST-46.
- llnl.dat: Cu(OH)2 and Y(OH)3.

## Choices that change results

- **Mn precipitates as Mn(OH)2, not MnOOH.** MnOOH needs an oxidant. Without one, the old setup never precipitated Mn and ran up to the NaOH limit. Aerated plants can oxidize Mn at lower pH, which is not modeled.
- **Solids cannot redissolve**, because they leave at each step.
- **Solver steps are smaller than the PHREEQC default**, because llnl.dat failed to converge in some feeds with 10 to 50 mmol of Fe.
