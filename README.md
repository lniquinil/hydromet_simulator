# Hydromet Simulator
### Fractionated precipitation simulator for hydrometallurgical brines

Brines from mining often mix Fe, Al, Ca, Mg, Mn, Zn, Cu, rare earths and sulfate. This simulator adds NaOH step by step, so metals precipitate one after another, and stops just before the metal you want to keep starts to precipitate (**Smart Stop**). Chemistry is computed by [PHREEQC](https://www.usgs.gov/software/phreeqc).

## Status

Version 0.5 (see `ENGINE_VERSION` in `engine.py`). Against published measurements, Mg is close, but **Fe and Al are far too soluble in acid water** in the default database. The AMD-calibrated and sulfate-solid options are closer on laboratory data, but field results are mixed. Read [docs/VALIDATION.md](docs/VALIDATION.md) before using the numbers. The ML module does not exist yet.

## Features

- Single tank or cascade. Solution flows one way, from each tank to the next.
- Smart Stop with adjustable loss limit, plus pH ceiling and NaOH and time limits. The app says which one stopped the run.
- Four chemistry options: `phreeqc.dat` (default), `llnl.dat`, `phreeqc.dat` with Fe and Al calibrated to one acid mine drainage study, and `phreeqc.dat` with two sulfate solids (schwertmannite and basaluminite). A missing mineral raises an error.
- Mass balance per stage and overall.
- NaOH optimization: most impurities removed for a maximum loss of the protected metal.
- Sensitivity to cutoff pH, temperature and concentrations.
- NaOH cost per hour, per kg of metal and per tonne of ore.
- CSV, Excel and PNG downloads. English and Portuguese.

Terms: **recovery** is the fraction of the protected metal that stays dissolved. **Removal** is the fraction of an impurity that precipitated.

## Run it

Tested with Python 3.12.

```bash
pip install -r requirements.txt
streamlit run app.py
python simulacao_base.py          # command line example
```

Development:

```bash
pip install -r requirements-dev.txt
python -m pytest
python scripts/precompute_presets.py     # after changing the engine or presets
python scripts/validate_literature.py
```

## Files

| File | Role |
|---|---|
| `app.py`, `plots.py`, `locales.py` | Screen, charts, text |
| `engine.py` | Chemistry, Smart Stop, cascade, mass balance, species list |
| `sensitivity.py` | Optimization and sensitivity |
| `economics.py` | NaOH cost |
| `export.py` | Downloads |
| `presets.py` | Illustrative feeds |
| `precompute.py`, `data/precomputed/` | Saved results for the presets |
| `scripts/`, `tests/`, `docs/` | Offline jobs, tests, validation |
| `database/llnl.dat` | LLNL database |

## Limits

Equilibrium only: no kinetics, no oxidation by air, no adsorption. Ni, Co and Li are not modeled. Presets are illustrative.

See [ROADMAP.md](ROADMAP.md) and [SIDE_IMPLEMENTATIONS.md](SIDE_IMPLEMENTATIONS.md).

## Author

**lniquinil**, Chemical Engineer, Minas Gerais, Brazil. [GitHub](https://github.com/lniquinil)
