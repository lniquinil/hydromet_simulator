"""Precompute optimizer and sensitivity results for every preset.

Run from the project root: python scripts/precompute_presets.py
Run it again whenever ENGINE_VERSION or a preset changes.
"""
import glob
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import DB_LABELS, PERDA_MAX_PADRAO, nome_limpo, obter_minerais
from precompute import PASTA, chave, gravar
from presets import COMPOSITION_PRESETS
from sensitivity import otimizar_naoh, rodar_analise_sensibilidade

PERDA = PERDA_MAX_PADRAO * 100

if __name__ == '__main__':
    for ext in ('parquet', 'json'):
        for antigo in glob.glob(os.path.join(PASTA, f'*.{ext}')):
            os.remove(antigo)
    for db in DB_LABELS:
        for nome, p in COMPOSITION_PRESETS.items():
            params, q = {'pH': p['pH'], 'temperature': p['temp']}, p['quimica']
            minerais = obter_minerais(q, db)
            for alvo in [nome_limpo(k) for k in q if k != 'S(6)']:
                t0 = time.time()
                o = otimizar_naoh(params, q, 'NaOH', minerais, alvo, database=db,
                                  perda_max_pct=PERDA)
                df = o.pop('df_curva')
                gravar(chave('otim', params, q, alvo, db, PERDA), o, df)
                if o['viavel']:
                    base, dfs = rodar_analise_sensibilidade(
                        params, q, 'NaOH', minerais, alvo, o['ph'], database=db)
                    gravar(chave('sens', params, q, alvo, db, PERDA), base, dfs)
                print(f'{db} {nome} {o} [{time.time() - t0:.1f}s]', flush=True)
