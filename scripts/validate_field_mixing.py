"""Independent field test: Leviathan mine drainage mixed with a clean creek.

Data: Nordstrom (2020), doi:10.3390/min10060547, tables 1 and 2 (15 June 1982).
None of these data were used to set any constant in this project.
Run from the project root: python scripts/validate_field_mixing.py
Writes data/validation_field.csv. Discussion: docs/VALIDATION.md.
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import pandas as pd

from engine import DB_AMD, DB_LLNL, DB_PHREEQC, DB_SULFATO, get_phreeqc

PESO = {'Al': 26.982, 'Ca': 40.078, 'Cl': 35.453, 'Fe': 55.845, 'Mg': 24.305,
        'Mn': 54.938, 'K': 39.098, 'Na': 22.990, 'S': 96.06, 'HCO3': 61.017, 'F': 18.998, 'Si': 60.084}
# mg/L. Columns were rebuilt from the PDF text and checked against the mixed water of
# table 2, scenario A.
LEVIATHAN = {'Al': 19.8, 'Ca': 82.2, 'Cl': 1.1, 'Fe(2)': 9.01, 'Fe(3)': 18.4 - 9.01,
             'Mg': 23.6, 'Mn': 3.04, 'K': 4.57, 'Na': 11.8, 'S(6)': 483, 'F': 0.52, 'Si': 46.4}
MOUNTAINEER = {'Al': 0.045, 'Ca': 13.7, 'Mg': 5.78, 'Mn': 0.022, 'K': 2.29,
               'Na': 6.83, 'S(6)': 1.89, 'Fe(2)': 0.0086, 'Fe(3)': 0.0013, 'F': 0.04, 'Si': 42.6}
MEDIDO = {'pH': 4.90, 'Al': 5.06}
CASOS = [('default', DB_PHREEQC, 'Fe(OH)3(a)', 'Al(OH)3(a)'),
         ('default with gibbsite', DB_PHREEQC, 'Fe(OH)3(a)', 'Gibbsite'),
         ('llnl', DB_LLNL, 'Fe(OH)3', 'Gibbsite'),
         ('AMD-calibrated', DB_AMD, 'Fe(OH)3_AMD', 'Al(OH)3_AMD'),
         ('sulfate solids', DB_SULFATO, 'Fe(OH)3(a) Schwertmannite', 'Al(OH)3(a) Basaluminite')]


def mmol(comp):
    return {k: v / PESO[k.split('(')[0]] for k, v in comp.items()}


def simular(db, fe, al, oxigenio):
    pp = get_phreeqc(db)
    a = pp.add_solution({'pH': 3.25, 'temp': 19.5, **mmol(LEVIATHAN)})
    b = pp.add_solution({'pH': 8.85, 'temp': 12.5, **mmol(MOUNTAINEER),
                         'Alkalinity': 94.3 / PESO['HCO3']})
    m = pp.mix_solutions({a: 0.44, b: 0.56})
    conservativo = m.total_element('Al') * PESO['Al']
    # CO2 aberto à atmosfera, como no artigo (log P = -3,5)
    for _ in range(3):
        fases = fe.split() + al.split()
        n = len(fases)
        gases = ['CO2(g)'] + (['O2(g)'] if oxigenio else [])
        m.equalize(fases + gases, [0] * n + [-3.5, -0.679][:len(gases)],
                   [0] * n + [10] * len(gases), [None] * (n + len(gases)))
    r = {'conservative_Al': conservativo, 'pH': m.pH, 'Al': m.total_element('Al') * PESO['Al'],
         'Fe': m.total_element('Fe') * PESO['Fe']}
    for s in (a, b, m):
        s.forget()
    return r


if __name__ == '__main__':
    linhas = []
    for nome, db, fe, al in CASOS:
        # o artigo oxida todo o Fe com O2; no córrego a maior parte continuou Fe(II)
        for ox in (False, True):
            linha = {'option': nome, 'O2': ox, 'Fe phase': fe, 'Al phase': al}
            try:
                linha.update(simular(db, fe, al, ox))
            except Exception as erro:
                linha['error'] = str(erro)[:200]
            linhas.append(linha)
    linhas.append({'option': 'MEASURED', **MEDIDO})
    linhas.append({'option': 'Nordstrom model C (amorphous Fe, Al)', 'pH': 5.36, 'Al': 5.90})
    linhas.append({'option': 'Nordstrom model B (goethite, gibbsite)', 'pH': 4.41, 'Al': 4.80})
    linhas.append({'option': 'Nordstrom model E (sulfate solids)', 'O2': True, 'pH': 4.57, 'Al': 3.67})
    df = pd.DataFrame(linhas)
    df.to_csv(os.path.join(RAIZ, 'data', 'validation_field.csv'), index=False)
    print(df.to_string())
