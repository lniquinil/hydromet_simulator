"""Compare the NaOH optimizer with brute force for every preset, metal and database.

Brute force: every dose (0, 1, 2, ... mmol) is a separate run from the fresh feed, with
no Smart Stop and no step refinement. The doses do not depend on the optimizer. Both use
the same PHREEQC engine, so this checks the search, not the chemistry.
Run from the project root: python scripts/check_optimizer.py
Writes data/optimizer_check.csv.
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import pandas as pd

from engine import (DB_LABELS, PARADA_LIMITE, PARADA_SATURADO, motor_titulacao_universal, nome_limpo,
                    obter_minerais, perda_alvo, remocao_impurezas)
from presets import COMPOSITION_PRESETS
from sensitivity import TOLERANCIA_PP, otimizar_naoh

PASSO = 1.0
PERDA = 1.0

if __name__ == '__main__':
    linhas = []
    for db in DB_LABELS:
        for nome, p in COMPOSITION_PRESETS.items():
            params, q = {'pH': p['pH'], 'temperature': p['temp']}, p['quimica']
            m = obter_minerais(q, db)
            for alvo in [nome_limpo(k) for k in q if k != 'S(6)']:
                o = otimizar_naoh(params, q, 'NaOH', m, alvo, database=db, perda_max_pct=PERDA)
                pts, dose = [], 0.0
                while True:
                    r = motor_titulacao_universal(
                        params, q, 'NaOH', m, alvo, database=db, perda_max=1.0, incremento=0.25,
                        refino=False, limite_reagente=dose + 1e-6)
                    if r.motivo == PARADA_SATURADO:
                        break
                    perda = perda_alvo(r.entrada, r.saida, alvo)
                    if perda > PERDA:
                        break
                    pts.append((r.naoh_mmol, remocao_impurezas(r.entrada, r.saida, alvo)))
                    if r.motivo != PARADA_LIMITE:     # chegou ao teto de pH
                        break
                    dose += PASSO
                melhor = max(x[1] for x in pts)
                naoh, rem = min(x for x in pts if x[1] >= melhor - TOLERANCIA_PP)
                # o otimizador não pode remover menos nem gastar mais de um passo a mais,
                # salvo quando o NaOH extra compra remoção
                ok = (o['remocao_pct'] >= melhor - 2 * TOLERANCIA_PP
                      and (o['naoh_mmol'] <= naoh + PASSO or o['remocao_pct'] > rem + 1e-6))
                linhas.append({'database': db, 'preset': nome, 'protected': alvo, 'runs': len(pts),
                               'opt_NaOH': o['naoh_mmol'], 'brute_NaOH': naoh,
                               'opt_removal_pct': o['remocao_pct'], 'brute_removal_pct': rem,
                               'brute_best_removal_pct': melhor, 'agree': ok})
                print(linhas[-1], flush=True)
                pd.DataFrame(linhas).to_csv(os.path.join(RAIZ, 'data', 'optimizer_check.csv'), index=False)
