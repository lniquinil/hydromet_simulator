"""
simulacao_base.py - Command line example: two tanks in cascade.
"""

import sys

from engine import calcular_balanco_global, obter_minerais, rodar_circuito_cascata

if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    quimica = {'Fe(3)': 10.0, 'Al': 5.0, 'Mg': 3.0, 'S(6)': 50.0}
    # T1 protege o Al (Fe sai); T2 protege o Mg (Al sai)
    tanques = rodar_circuito_cascata({'pH': 2.0, 'temperature': 25.0}, quimica, 'NaOH',
                                     obter_minerais(quimica), ['Al', 'Mg'])
    for i, r in enumerate(tanques, start=1):
        print(f'Tanque {i} (protege {r.alvo}): pH {r.ph:.2f}, '
              f'NaOH {r.naoh_mmol:.2f} mmol, parada: {r.motivo}')
    print(calcular_balanco_global(tanques).round(3).to_string(index=False))
