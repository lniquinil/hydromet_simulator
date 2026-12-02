"""Compare modeled solubility with published measurements.

Run from the project root: python scripts/validate_literature.py
Writes data/validation_al.csv and data/validation_acid.csv. See docs/VALIDATION.md.
"""
import math
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import pandas as pd

from engine import DB_AMD, DB_LLNL, DB_PHREEQC, DB_SULFATO, get_phreeqc

# Hem & Roberson (1967), USGS WSP 1827-A, table 2: dissolved Al (mol/L), solutions 1-5.
# The scan lost the exponent of the column; 1e-4 was recovered from the activities and
# constants in the same row.
AL_ALCALINO = {7.50: 0.063e-4, 8.00: 0.208e-4, 8.50: 0.722e-4, 9.00: 2.30e-4, 9.26: 4.45e-4}

# Mitchell & Wildeman (1996), doi:10.21000/JASMR96010681, text of p. 683-685, mg/L.
# (element, pH, lowest, highest). At pH 3.5 only the average is given.
ACIDO = [('Fe', 3.0, 1.3, 4.2), ('Fe', 3.5, 0.10, 0.10), ('Al', 4.0, 19, 46), ('Al', 4.7, 0.12, 0.27)]
PESO = {'Fe': 55.845, 'Al': 26.982}
CHAVE = {'Fe': 'Fe(3)', 'Al': 'Al'}
FASES = [(DB_PHREEQC, 'Fe', 'Fe(OH)3(a)'), (DB_LLNL, 'Fe', 'Fe(OH)3'),
         (DB_PHREEQC, 'Al', 'Al(OH)3(a)'), (DB_PHREEQC, 'Al', 'Gibbsite'), (DB_LLNL, 'Al', 'Gibbsite'),
         # calibrado com os próprios dados ácidos: ali é conferência, não validação
         (DB_AMD, 'Fe', 'Fe(OH)3_AMD'), (DB_AMD, 'Al', 'Al(OH)3_AMD'),
         (DB_SULFATO, 'Fe', 'Schwertmannite'), (DB_SULFATO, 'Al', 'Basaluminite')]
# The paper does not give the sulfate level of each sample, so three levels are tried.
SULFATO_MMOL = (1.0, 10.0, 50.0)


def solubilidade_mmol(db, elemento, fase, ph, sulfato):
    """Total dissolved metal (mmol/kgw) at which the phase is just saturated.

    None when the solid dissolves more than 1000 mmol/kgw or the solver fails.
    """
    pp = get_phreeqc(db)

    def si(log_c):
        s = pp.add_solution({'pH': ph, 'temp': 25, CHAVE[elemento]: 10 ** log_c, 'S(6)': sulfato})
        try:
            return s.si(fase)
        finally:
            s.forget()
    a, b = -5.0, 3.0
    for _ in range(40):
        m = (a + b) / 2
        try:
            alto = si(m) > 0
        except Exception:
            return None
        a, b = (a, m) if alto else (m, b)
    return None if b > 2.99 else 10 ** b


if __name__ == '__main__':
    linhas = []
    for db, el, fase in FASES:
        if el != 'Al' or fase == 'Basaluminite':    # aquele estudo não tinha sulfato
            continue
        pp = get_phreeqc(db)
        for ph, med in AL_ALCALINO.items():
            s = pp.add_solution({'pH': ph, 'temp': 25, 'Na': 10, 'Cl': 10, 'Al': f'1 {fase}'})
            mod = s.total_element('Al', units='mol')
            s.forget()
            linhas.append({'database': db, 'phase': fase, 'pH': ph, 'measured_mol_L': med,
                           'model_mol_kgw': mod, 'log10_model_over_measured': math.log10(mod / med)})
    df = pd.DataFrame(linhas)
    df.to_csv(os.path.join(RAIZ, 'data', 'validation_al.csv'), index=False)
    print(df.groupby(['database', 'phase'])['log10_model_over_measured'].agg(['mean', 'min', 'max']))

    linhas = []
    for db, el, fase in FASES:
        for elem, ph, lo, hi in ACIDO:
            if elem != el:
                continue
            for so4 in SULFATO_MMOL:
                c = solubilidade_mmol(db, el, fase, ph, so4)
                linhas.append({'database': db, 'phase': fase, 'pH': ph, 'sulfate_mmol': so4,
                               'measured_low_mg_L': lo, 'measured_high_mg_L': hi,
                               'model_mg_kgw': None if c is None else c * PESO[el]})
    df = pd.DataFrame(linhas)
    df.to_csv(os.path.join(RAIZ, 'data', 'validation_acid.csv'), index=False)
    print(df.to_string())
