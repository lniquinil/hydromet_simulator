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
- In acid, gibbsite fits Al far better than the Al(OH)3(a) the app uses in phreeqc.dat. For fresh solid in alkaline water (next section), Al(OH)3(a) is closer.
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

This is **not a validation**: the same data set the constants. Another study is needed to test it. The constants were derived with MINTEQA2, whose other constants differ from phreeqc.dat, and no temperature dependence is known. Outside pH 3 to 4.7 the option is untested or worse: in alkaline water (next section) it makes Al about 115 times too insoluble.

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
