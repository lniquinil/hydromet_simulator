# Validation

**Status: partial.** Al was compared with measurements. Mg was compared with a secondary source only. Fe, Mn, Zn, Cu and the REE were not validated.

## Aluminum: measured, primary source read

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
- phreeqc.dat is closer, so it stays the default.
- llnl.dat starts Al precipitation too early for a freshly formed solid.
- The test covers pH 7.5 to 9.3. The simulator mostly uses acid Al chemistry (pH 4 to 5), where this comparison is only indirect.

In the acid range the paper gives Ks0 = 10^-32.65 (± 0.3) for microcrystalline gibbsite. In the Al(OH)3 + 3H+ form that is 9.35 (42 - 32.65), against 10.8 for Al(OH)3(a) and 8.11 for gibbsite in phreeqc.dat. The same picture: the model brackets the measurement.

Reproduce: `python scripts/validate_literature.py`.

## Magnesium: secondary source only

[Pannach et al. (2023)](https://www.frontiersin.org/articles/10.3389/fnuen.2023.1188789) lists lg K = 17.01 ± 0.1 and 17.16 ± 0.1 (attributed to Altmaier et al. 2003) and 17.05 ± 0.2 (Xiong 2008). We did not read the two original papers. Their reaction is assumed to be Mg(OH)2 + 2H+ = Mg2+ + 2H2O, which we could not confirm.

In that form the simulator uses 16.84 (phreeqc.dat, added by this project) and 16.30 (llnl.dat). Both are lower, so the model makes Mg less soluble. No solubility curve was compared.

## Iron: not validated

We could not open a primary source (Stefánsson 2007, doi:10.1021/es070174h, was blocked), so no number is quoted.

## Constants that nobody has checked yet

All come from the original project and were kept unchanged:
- phreeqc.dat: Brucite, Cu(OH)2, and every REE constant (hydroxides and hydrolysis). The code attributed them to Wood (1990), Sholkovitz (1992) and NIST-46.
- llnl.dat: Cu(OH)2 and Y(OH)3.

## Choices that change results

- **Mn precipitates as Mn(OH)2, not MnOOH.** MnOOH needs an oxidant. Without one, the old setup never precipitated Mn and ran up to the NaOH limit. Aerated plants can oxidize Mn at lower pH, which is not modeled.
- **Solids cannot redissolve**, because they leave at each step.
- **Solver steps are smaller than the PHREEQC default**, because llnl.dat failed to converge in some feeds with 10 to 50 mmol of Fe.
