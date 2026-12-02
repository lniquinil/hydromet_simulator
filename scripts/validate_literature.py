"""Compare modeled Al solubility with Hem & Roberson (1967), USGS WSP 1827-A, table 2.

Run from the project root: python scripts/validate_literature.py
Writes data/validation_al.csv. Discussion: docs/VALIDATION.md.
"""
import math
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import pandas as pd

from engine import DB_LLNL, DB_PHREEQC, get_phreeqc

# Dissolved Al (mol/L), solid aged 16-24 h, solutions 1-5. The scan lost the exponent
# of the column; 1e-4 was recovered from the activities and constants in the same row.
MEDIDO = {7.50: 0.063e-4, 8.00: 0.208e-4, 8.50: 0.722e-4, 9.00: 2.30e-4, 9.26: 4.45e-4}

CASOS = [(DB_PHREEQC, 'Al(OH)3(a)'), (DB_PHREEQC, 'Gibbsite'), (DB_LLNL, 'Gibbsite')]

if __name__ == '__main__':
    linhas = []
    for db, fase in CASOS:
        pp = get_phreeqc(db)
        for ph, med in MEDIDO.items():
            s = pp.add_solution({'pH': ph, 'temp': 25, 'Na': 10, 'Cl': 10, 'Al': f'1 {fase}'})
            mod = s.total_element('Al', units='mol')
            s.forget()
            linhas.append({'database': db, 'phase': fase, 'pH': ph, 'measured_mol_L': med,
                           'model_mol_kgw': mod, 'log10_model_over_measured': math.log10(mod / med)})
    df = pd.DataFrame(linhas)
    df.to_csv(os.path.join(RAIZ, 'data', 'validation_al.csv'), index=False)
    print(df.to_string())
    print(df.groupby(['database', 'phase'])['log10_model_over_measured'].agg(['mean', 'min', 'max']))
